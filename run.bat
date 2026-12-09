@echo off
setlocal

if "%~1"=="test" goto :run_test
if "%~1"=="asm" goto :run_asm
if "%~1"=="run" goto :run_vm
if "%~1"=="demo" goto :run_demo

echo Usage:
echo   run.bat test
echo   run.bat asm ^<source.asm^> ^<output.bin^> [--test]
echo   run.bat run ^<program.bin^> ^<dump.csv^> ^<start:end^>
echo   run.bat demo
exit /b 1

:run_test
python -m unittest discover -s tests -v
exit /b %errorlevel%

:run_asm
shift
python -m src.assembler %1 %2 %3 %4 %5
exit /b %errorlevel%

:run_vm
shift
python -m src.interpreter %1 %2 %3 %4 %5
exit /b %errorlevel%

:run_demo
set "TMP_BIN=%TEMP%\uvm_vector_min6.bin"
set "TMP_CSV=%TEMP%\uvm_vector_min6.csv"
python -m src.assembler tests/programs/vector_min6.asm "%TMP_BIN%"
if errorlevel 1 exit /b %errorlevel%
python -m src.interpreter "%TMP_BIN%" "%TMP_CSV%" 1000:1015
if errorlevel 1 exit /b %errorlevel%
type "%TMP_CSV%"
del /q "%TMP_BIN%" "%TMP_CSV%" >nul 2>&1
exit /b 0
