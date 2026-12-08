@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Build Jiangsu 13-City Map Coloring Program (C99)
echo ============================================================

set "GCC_CMD="
where gcc >nul 2>&1
if not errorlevel 1 set "GCC_CMD=gcc"
if "%GCC_CMD%"=="" if exist "D:\tmp\mingw64\bin\gcc.exe" set "GCC_CMD=D:\tmp\mingw64\bin\gcc.exe"
if "%GCC_CMD%"=="" if exist "C:\mingw64\bin\gcc.exe" set "GCC_CMD=C:\mingw64\bin\gcc.exe"
if "%GCC_CMD%"=="" if exist "C:\msys64\mingw64\bin\gcc.exe" set "GCC_CMD=C:\msys64\mingw64\bin\gcc.exe"

if "%GCC_CMD%"=="" (
    echo [ERROR] GCC compiler not found. Please install MinGW-w64 or Dev-C++.
    exit /b 1
)

echo Compiler: %GCC_CMD%
"%GCC_CMD%" -O2 -Wall -Wextra -std=c99 src\main.c src\graph.c src\coloring.c src\io_util.c -o jiangsu_coloring.exe
if errorlevel 1 (
    echo [FAILED] Compilation error!
    exit /b 1
)

echo [SUCCESS] Built jiangsu_coloring.exe
echo.
echo Usage:
echo   1. Interactive menu  : jiangsu_coloring.exe
echo   2. Auto 7/6/5/4 mode : jiangsu_coloring.exe --auto
echo   3. Textbook 5.6 test : jiangsu_coloring.exe --test-textbook
echo.
endlocal
