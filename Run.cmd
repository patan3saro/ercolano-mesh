@echo off
setlocal
pushd "%~dp0" || exit /b 1
where py >nul 2>nul
if errorlevel 1 (
    python -B run.py %*
) else (
    py -3.12 -V >nul 2>nul
    if errorlevel 1 (
        py -3 -B run.py %*
    ) else (
        py -3.12 -B run.py %*
    )
)
set "result=%errorlevel%"
popd
pause
exit /b %result%
