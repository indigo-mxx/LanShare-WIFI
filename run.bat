@echo off
title LanShare - 局域网文件分享
chcp 65001 >nul

echo ============================================
echo    LanShare - 局域网文件分享
echo ============================================
echo.

:: 定位脚本所在目录
cd /d "%~dp0"

:: 检测 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10 或更高版本
    echo        下载地址: https://www.python.org/downloads/
    echo.
    echo 或者直接使用 dist\LanShare.exe（无需安装 Python）
    pause
    exit /b 1
)

:: 检测 Flask 是否已安装
python -c "import flask" 2>nul
if %errorlevel% neq 0 (
    echo Flask 未安装，正在自动安装依赖...
    pip install -r requirements.txt -q
    if %errorlevel% neq 0 (
        echo [错误] 依赖安装失败，请手动执行: pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo 依赖安装完成
    echo.
)

:: 启动图形界面
echo 正在启动 LanShare 图形界面...
echo.
python gui.py

:: 如果异常退出则暂停
if %errorlevel% neq 0 (
    echo.
    echo [提示] 程序异常退出，错误码: %errorlevel%
    pause
)