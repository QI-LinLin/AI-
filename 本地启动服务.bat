@echo off
chcp 65001 >nul
title Running Hub 本地服务

echo.
echo ========================================
echo   Running Hub 本地服务启动
echo ========================================
echo.

REM 获取本机IP
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /i "IPv4" ^| findstr "192.168"') do (
    set "LOCAL_IP=%%i"
    set "LOCAL_IP=!LOCAL_IP: =!"
)

echo 🖥️  本地电脑IP: %LOCAL_IP%
echo 📱 手机访问地址: http://%LOCAL_IP%:5001
echo 🌐 局域网访问地址: http://%LOCAL_IP%:5001
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，请先安装
    pause
    exit /b 1
)

REM 检查文件
if not exist "workflow_web_app.py" (
    echo ❌ 未找到workflow_web_app.py
    pause
    exit /b 1
)

REM 安装依赖
echo 📦 检查Python依赖...
pip install -r requirements.txt

REM 创建目录
if not exist "uploads" mkdir uploads
if not exist "outputs" mkdir outputs

REM 配置环境变量
if not exist ".env" (
    copy "env.example" ".env"
    echo 📝 请编辑.env文件设置API密钥
)

echo.
echo 🚀 启动服务中...
echo 💡 确保手机和电脑在同一WiFi网络
echo 🔥 如无法访问，请检查Windows防火墙设置
echo.
echo 按 Ctrl+C 停止服务
echo.

REM 启动Flask应用
python workflow_web_app.py

pause 