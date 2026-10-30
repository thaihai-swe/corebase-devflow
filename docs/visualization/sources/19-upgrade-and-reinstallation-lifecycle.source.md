# Upgrade and Reinstallation Lifecycle

```mermaid
flowchart TD
    A["Select host and mode"]
    B["Read central SHA-256 manifest"]
    C["Check managed file ownership and modifications"]
    D["Unowned or modified?"]
    E["Block and report; preserve files"]
    F["Apply managed updates atomically"]
    G["Preserve project-owned docs and artifacts"]
    H["Validate installation integrity"]
    I["Uninstall selected host only"]
    J["Keep shared runtime while any host registered"]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    F --> G
    G --> H
    B --> I
    I --> J
```

> No overwrite of modified/unowned managed files; no project document replacement.

Source: `corebase-devflow(4).zip` repository README, installation guide, practical examples, and shared contracts.
