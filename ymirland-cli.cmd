@echo off
rem YmirLand command line from a source checkout (every feature, serve, mcp, manifest, call).
setlocal
set "PYTHONPATH=%~dp0;%PYTHONPATH%"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=py -3"
%PY% -c "import sys; from ymirland.desktop import cli_main; sys.exit(cli_main())" %*
