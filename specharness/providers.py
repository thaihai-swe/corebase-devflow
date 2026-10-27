"""Optional tool-provider and MCP registry configuration and execution."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from .state import ContractError, digest, load, locked, save, within

VALID_CATEGORIES = {"review", "code-intelligence", "security-scan", "mcp"}
VALID_MODES = {"optional", "required"}


def _candidate_registry_paths(root: Path) -> list[Path]:
    return [
        within(root, ".devflow/providers.json") if (root / ".devflow/providers.json").is_file() else None,
        within(root, "shared/tool-providers-registry.json") if (root / "shared/tool-providers-registry.json").is_file() else None,
        within(root, ".agents/shared/tool-providers-registry.json") if (root / ".agents/shared/tool-providers-registry.json").is_file() else None,
        Path(__file__).resolve().parent.parent / "shared/tool-providers-registry.json",
    ]


def load_registry(root: Path) -> list[dict]:
    for candidate in _candidate_registry_paths(root):
        if candidate and candidate.is_file():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
                providers = data.get("providers")
                if isinstance(providers, list):
                    return providers
            except (OSError, json.JSONDecodeError):
                continue
    return []


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    block = parts[1]
    result = {}
    current_key = None
    sub_key = None
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "providers:":
            current_key = "providers"
            result[current_key] = {}
            continue
        if current_key == "providers":
            m_cat = re.match(r"^([a-zA-Z0-9_-]+):$", line)
            if m_cat:
                sub_key = m_cat.group(1)
                result["providers"][sub_key] = {}
                continue
            m_val = re.match(r"^([a-zA-Z0-9_-]+):\s*([^#]+)", line)
            if m_val and sub_key:
                k = m_val.group(1).strip()
                v = m_val.group(2).strip()
                result["providers"][sub_key][k] = v
    return result


def load_config(root: Path) -> dict:
    config_file = root / "docs/00-project/tool-providers.md"
    if not config_file.is_file():
        # Fallback to legacy or alternate location
        for alt in (root / "project/tool-providers.md", root / ".devflow/tool-providers.md"):
            if alt.is_file():
                config_file = alt
                break
    if not config_file.is_file():
        return {}
    text = config_file.read_text(encoding="utf-8", errors="replace")
    parsed = parse_frontmatter(text)
    return parsed.get("providers", {})


def list_providers(root: Path) -> dict:
    registry = load_registry(root)
    config = load_config(root)
    items = []
    for item in registry:
        pid = item.get("id")
        cat = item.get("category", "unknown")
        exe = item.get("executable", "")
        cfg = config.get(cat, {})
        active = cfg.get("active") == pid
        mode = cfg.get("mode", "optional")
        path_binary = shutil.which(exe) if exe else None
        items.append({
            "id": pid,
            "category": cat,
            "executable": exe,
            "description": item.get("description", ""),
            "available": path_binary is not None,
            "binary_path": path_binary,
            "active": active,
            "mode": mode,
            "guide": item.get("guide", ""),
            "actions": sorted((item.get("actions") or {}).keys()),
        })
    return {
        "status": "ok",
        "providers": items,
        "active_configuration": config,
    }


def check_provider(root: Path, provider_id: str) -> dict:
    registry = load_registry(root)
    provider = next((p for p in registry if p.get("id") == provider_id), None)
    if not provider:
        raise ContractError(f"Unknown tool provider: {provider_id}")
    exe = provider.get("executable", "")
    bin_path = shutil.which(exe) if exe else None
    cat = provider.get("category", "unknown")
    cfg = load_config(root).get(cat, {})
    return {
        "id": provider_id,
        "category": cat,
        "executable": exe,
        "available": bin_path is not None,
        "binary_path": bin_path,
        "active": cfg.get("active") == provider_id,
        "mode": cfg.get("mode", "optional"),
        "actions": sorted((provider.get("actions") or {}).keys()),
        "guide": provider.get("guide", ""),
    }


def run_provider(root: Path, provider_id: str, action: str, extra_args: list[str] | None = None, timeout: int = 60, task: str | None = None) -> dict:
    if task is not None and (timeout < 1 or timeout > 600):
        raise ContractError("timeout out of range")
    registry = load_registry(root)
    provider = next((p for p in registry if p.get("id") == provider_id), None)
    if not provider:
        raise ContractError(f"Unknown tool provider: {provider_id}")
    actions = provider.get("actions") or {}
    if action not in actions:
        raise ContractError(f"Provider '{provider_id}' does not support action: '{action}'. Available: {sorted(actions.keys())}")
    cmd = list(actions[action])
    if extra_args:
        cmd.extend(extra_args)
    exe = provider.get("executable", "")
    bin_path = shutil.which(exe) if exe else None
    cat = provider.get("category", "unknown")
    cfg = load_config(root).get(cat, {})
    mode = cfg.get("mode", "optional")

    source_snapshot = None
    evidence_key = f"provider:{provider_id}:{action}"
    if task is not None:
        with locked(root):
            db = load(root)
            item = db.get("tasks", {}).get(task)
            if item is None:
                raise ContractError(f"Unknown task: {task}")
            declared = { (check.get("provider"), check.get("action")) for check in item.get("provider_checks", []) if isinstance(check, dict) }
            if (provider_id, action) not in declared:
                raise ContractError("Provider action is not declared for this task")
            if item.get("invalidated"):
                raise ContractError("Task invalidated")
            source_snapshot = {
                rel: digest(within(root, rel).read_bytes()) if within(root, rel).is_file() else None
                for rel, meta in db.get("sources", {}).items()
                if task in meta.get("required_for", []) or "*" in meta.get("required_for", [])
            }
            if any(sha is None or db["sources"][rel].get("sha256") != sha for rel, sha in source_snapshot.items()):
                raise ContractError("Cannot execute against stale declared sources")

    def record_task_result(result: dict) -> dict:
        if task is None:
            return result
        with locked(root):
            db = load(root)
            item = db.get("tasks", {}).get(task)
            if item is None or (provider_id, action) not in {
                (check.get("provider"), check.get("action"))
                for check in item.get("provider_checks", []) if isinstance(check, dict)
            }:
                raise ContractError("Task provider check changed during execution")
            current = {
                rel: digest(within(root, rel).read_bytes()) if within(root, rel).is_file() else None
                for rel in source_snapshot
            }
            if item.get("invalidated") or current != source_snapshot or any(
                db.get("sources", {}).get(rel, {}).get("sha256") != sha
                for rel, sha in source_snapshot.items()
            ):
                result = {**result, "status": "BLOCKED", "reason": "Task or source changed during provider execution."}
            evidence = {
                "status": result.get("status", "FAILED"),
                "verified": result.get("status") == "PASS",
                "origin": "local_provider",
                "provider": provider_id,
                "action": action,
                "command": result.get("command", cmd),
                "exit_code": result.get("exit_code"),
                "output": (result.get("stdout", "") + "\n" + result.get("stderr", ""))[-12000:],
                "source_sha256": source_snapshot,
            }
            db.setdefault("evidence", {}).setdefault(task, {})[evidence_key] = evidence
            save(root, db)
        return result

    if not bin_path:
        if mode == "optional":
            return record_task_result({
                "provider": provider_id,
                "action": action,
                "status": "DEFERRED",
                "reason": f"Provider executable '{exe}' not found in PATH; mode is optional.",
            })
        if task is not None:
            return record_task_result({"provider": provider_id, "action": action, "status": "BLOCKED", "reason": f"Provider executable '{exe}' is required but not found in PATH."})
        raise ContractError(f"Provider executable '{exe}' is required but not found in PATH.")

    try:
        proc = subprocess.run(
            cmd,
            cwd=str(root),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return record_task_result({
            "provider": provider_id,
            "action": action,
            "status": "PASS" if proc.returncode == 0 else "FAILED",
            "exit_code": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "command": cmd,
        })
    except subprocess.TimeoutExpired as exc:
        return record_task_result({
            "provider": provider_id,
            "action": action,
            "status": "TIMEOUT",
            "timeout_seconds": timeout,
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
        })
