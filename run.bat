@echo off
setlocal

if "%~1"=="test" goto :run_test
if "%~1"=="asm" goto :run_asm

echo Usage:
echo   run.bat test
echo   run.bat asm ^<source.asm^> ^<output.bin^> [--test]
exit /b 1

:run_test
python -m unittest discover -s tests -v
exit /b %errorlevel%

:run_asm
shift
python -m src.assembler %1 %2 %3 %4 %5
exit /b %errorlevel%
