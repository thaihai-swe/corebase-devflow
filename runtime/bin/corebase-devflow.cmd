@echo off
REM CoreBase DevFlow v2 Windows launcher (Python 3.9+ stdlib only; never invokes an AI skill).
setlocal
set "BIN_DIR=%~dp0"
for %%I in ("%BIN_DIR%..") do set "RUNTIME_DIR=%%~fI"
for %%I in ("%RUNTIME_DIR%\..") do set "PROJECT_DIR=%%~fI"
if "%PYTHON%"=="" set "PYTHON=python"
set "PYTHONDONTWRITEBYTECODE=1"
if "%PYTHONPATH%"=="" (set "PYTHONPATH=%RUNTIME_DIR%") else (set "PYTHONPATH=%RUNTIME_DIR%;%PYTHONPATH%")

set "CMD=%~1"
if "%CMD%"=="" goto :help
if "%CMD%"=="--help" goto :help
if "%CMD%"=="-h" goto :help
if "%CMD%"=="help" goto :help
shift

if "%CMD%"=="context"   "%PYTHON%" -m devflow_runtime.context.cli %* & exit /b %ERRORLEVEL%
if "%CMD%"=="task"      "%PYTHON%" -m devflow_runtime.tasks.cli %* & exit /b %ERRORLEVEL%
if "%CMD%"=="check"     "%PYTHON%" -m devflow_runtime.validators.check_cli %* & exit /b %ERRORLEVEL%
if "%CMD%"=="workflow"  "%PYTHON%" -m devflow_runtime.workflow.cli %* & exit /b %ERRORLEVEL%
if "%CMD%"=="impact"    "%PYTHON%" -m devflow_runtime.workflow.impact %* & exit /b %ERRORLEVEL%
if "%CMD%"=="quality"   "%PYTHON%" -m devflow_runtime.quality %* & exit /b %ERRORLEVEL%
if "%CMD%"=="providers" "%PYTHON%" -m devflow_runtime.providers %* & exit /b %ERRORLEVEL%
if "%CMD%"=="doctor"    "%PYTHON%" -m devflow_runtime.doctor --project "%PROJECT_DIR%" doctor %* & exit /b %ERRORLEVEL%
if "%CMD%"=="lifecycle" "%PYTHON%" -m devflow_runtime.doctor --project "%PROJECT_DIR%" lifecycle %* & exit /b %ERRORLEVEL%

echo Unknown command. Run corebase-devflow --help. 1>&2
exit /b 2

:help
echo Usage: corebase-devflow {context^|task^|check^|workflow^|impact^|quality^|providers^|doctor^|lifecycle} [options]
echo Exit codes: 0=OK, 1=ERROR, 2=CLI_USAGE, 3=REVIEW_REQUIRED. No automatic skill invocation.
exit /b 0
