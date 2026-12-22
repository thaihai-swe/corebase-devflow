@echo off
REM CoreBase DevFlow Windows launcher (Python 3.9+ stdlib only; never invokes an AI skill).
setlocal EnableExtensions DisableDelayedExpansion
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

set "MODULE="
if "%CMD%"=="context"   set "MODULE=context.cli"
if "%CMD%"=="task"      set "MODULE=tasks.cli"
if "%CMD%"=="check"     set "MODULE=validators.check_cli"
if "%CMD%"=="workflow"  set "MODULE=workflow.cli"
if "%CMD%"=="trace"     set "MODULE=workflow.trace"
if "%CMD%"=="impact"    set "MODULE=workflow.impact"
if "%CMD%"=="quality"   set "MODULE=quality"
if "%CMD%"=="okf"       set "MODULE=okf"
if defined MODULE goto :run
if "%CMD%"=="doctor" goto :run_project
if "%CMD%"=="lifecycle" goto :run_project

echo Unknown command. Run corebase-devflow --help. 1>&2
exit /b 2

:run
REM Strip the subcommand in Python because SHIFT leaves %%* intact.
"%PYTHON%" -c "import runpy, sys; m = sys.argv.pop(1); sys.argv.pop(1); runpy.run_module('devflow_runtime.' + m, run_name='__main__')" "%MODULE%" %*
exit /b

:run_project
"%PYTHON%" -c "import runpy, sys; p = sys.argv.pop(1); sys.argv[1:1] = ['--project', p]; runpy.run_module('devflow_runtime.doctor', run_name='__main__')" "%PROJECT_DIR%" %*
exit /b

:help
echo Usage: corebase-devflow {context^|task^|check^|workflow^|trace^|impact^|quality^|okf^|doctor^|lifecycle} [options]
echo Exit codes: 0=OK, 1=ERROR, 2=CLI_USAGE, 3=REVIEW_REQUIRED. No automatic skill invocation.
exit /b 0
