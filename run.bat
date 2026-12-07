@echo off
setlocal

if "%~1"=="test" (
    python -m unittest discover -s tests -v
    exit /b %errorlevel%
)

if "%~1"=="asm" (
    shift
    python -m src.assembler %1 %2 %3 %4 %5
    exit /b %errorlevel%
)

echo Usage:
echo   run.bat test
echo   run.bat asm ^<source.asm^> ^<output.bin^> [--test]
exit /b 1
