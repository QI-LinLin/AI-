@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Running Hub 工作流 - Windows服务器部署
echo ========================================
echo.

color 0B

echo 🖥️  Windows服务器部署脚本
echo 服务器IP: 134.175.104.209
echo 用户名: Administrator
echo.

echo 📋 部署步骤：
echo.

echo 1️⃣  安装Python 3.9+
echo    下载地址: https://www.python.org/downloads/
echo    ✅ 勾选 "Add Python to PATH"
echo.

echo 2️⃣  安装Git
echo    下载地址: https://git-scm.com/download/win
echo.

echo 3️⃣  创建项目目录
echo    在服务器上创建: C:\running-hub-workflow
echo.

echo 4️⃣  上传项目文件
echo    将 temp_deploy 目录中的所有文件复制到服务器
echo.

echo 5️⃣  安装Python依赖
echo    cd C:\running-hub-workflow
echo    pip install -r requirements.txt
echo.

echo 6️⃣  配置环境变量
echo    复制 env.example 为 .env
echo    编辑 .env 文件，设置 RUNNING_HUB_API_KEY
echo.

echo 7️⃣  启动服务
echo    python workflow_web_app.py
echo.

echo 8️⃣  访问测试
echo    http://134.175.104.209:5001
echo.

echo 🔧 Windows防火墙配置：
echo    控制面板 → 系统和安全 → Windows Defender防火墙
echo    → 高级设置 → 入站规则 → 新建规则
echo    → 端口 → TCP → 特定本地端口 → 5001
echo.

echo 📱 手机访问地址：
echo    http://134.175.104.209:5001
echo.

pause 