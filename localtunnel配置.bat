@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   localtunnel 快速内网穿透
echo ========================================
echo.

color 0D

echo ⚡ localtunnel - 最简单的内网穿透工具
echo.

echo 📋 快速配置：
echo.

echo 1️⃣  安装Node.js
echo    访问: https://nodejs.org/
echo    下载并安装最新LTS版本
echo    安装时勾选 "Add to PATH"
echo.

echo 2️⃣  验证Node.js安装
echo    打开命令行执行:
echo    node --version
echo    npm --version
echo.

echo 3️⃣  安装localtunnel
echo    npm install -g localtunnel
echo.

echo 4️⃣  启动本地服务
echo    python workflow_web_app.py
echo    确保服务运行在端口5001
echo.

echo 5️⃣  启动内网穿透
echo    新开命令行窗口:
echo    lt --port 5001
echo.

echo 6️⃣  获取公网地址
echo    localtunnel会显示:
echo    your url is: https://abc-123.loca.lt
echo.

echo 7️⃣  手机访问
echo    直接在手机浏览器访问显示的地址
echo.

echo 💡 优势:
echo    - 完全免费
echo    - 无需注册
echo    - 一条命令启动
echo    - 支持HTTPS
echo.

echo ⚠️  缺点:
echo    - 稳定性一般
echo    - 速度较慢
echo    - 每次重启地址变化
echo    - 可能被墙
echo.

echo 🔧 高级用法:
echo    lt --port 5001 --subdomain myapp
echo    (需要付费才能使用自定义子域名)
echo.

pause 