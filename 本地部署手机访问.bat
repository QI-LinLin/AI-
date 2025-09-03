@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   本地电脑部署 - 手机访问配置
echo ========================================
echo.

color 0E

echo 📱 本地部署手机访问方案
echo.

echo 🔍 检查网络配置...
echo.

REM 获取本机IP地址
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /i "IPv4"') do (
    set "ip=%%i"
    set "ip=!ip: =!"
    if not "!ip!"=="" (
        echo 💻 电脑内网IP: !ip!
    )
)

echo.
echo 📋 配置步骤：
echo.

echo 1️⃣  确保电脑和手机在同一WiFi网络
echo    - 电脑连接WiFi: %COMPUTERNAME%
echo    - 手机连接同一WiFi网络
echo.

echo 2️⃣  配置Windows防火墙
echo    - 允许Python程序通过防火墙
echo    - 或临时关闭防火墙测试
echo.

echo 3️⃣  启动服务
echo    - 运行: python workflow_web_app.py
echo    - 确保绑定到 0.0.0.0:5001
echo.

echo 4️⃣  手机访问地址
for /f "tokens=2 delims=:" %%i in ('ipconfig ^| findstr /i "IPv4"') do (
    set "ip=%%i"
    set "ip=!ip: =!"
    if not "!ip!"=="" (
        echo    📱 http://!ip!:5001
    )
)
echo.

echo 5️⃣  测试连通性
echo    - 手机浏览器访问上述地址
echo    - 或使用ping测试: ping 电脑IP
echo.

echo ⚠️  限制说明：
echo    ❌ 手机4G/5G网络无法直接访问
echo    ❌ 不同WiFi网络无法访问  
echo    ❌ 电脑关机后服务停止
echo    ✅ 同一WiFi下可正常访问
echo    ✅ 局域网内所有设备可访问
echo.

echo 🔧 如需外网访问，请考虑：
echo    - 使用云服务器部署
echo    - 配置内网穿透工具
echo    - 使用动态域名服务
echo.

pause 