@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   ngrok 内网穿透配置指南
echo ========================================
echo.

color 0C

echo 🌐 ngrok - 最稳定的内网穿透工具
echo.

echo 📋 配置步骤：
echo.

echo 1️⃣  注册ngrok账号
echo    访问: https://ngrok.com/
echo    点击 "Sign up" 注册免费账号
echo.

echo 2️⃣  下载ngrok
echo    登录后访问: https://dashboard.ngrok.com/get-started/setup
echo    下载 Windows 版本
echo    解压到: C:\ngrok\
echo.

echo 3️⃣  获取认证令牌
echo    在ngrok控制台复制你的authtoken
echo    类似: 2abc123def456ghi789jkl
echo.

echo 4️⃣  配置认证
echo    打开命令行，执行:
echo    cd C:\ngrok
echo    ngrok.exe authtoken 你的token
echo.

echo 5️⃣  启动本地服务
echo    在项目目录运行:
echo    python workflow_web_app.py
echo    (确保服务运行在 localhost:5001)
echo.

echo 6️⃣  启动ngrok穿透
echo    新开命令行窗口:
echo    cd C:\ngrok
echo    ngrok.exe http 5001
echo.

echo 7️⃣  获取公网地址
echo    ngrok会显示类似:
echo    Forwarding: https://abc123.ngrok.io -^> http://localhost:5001
echo.

echo 8️⃣  手机访问测试
echo    在手机浏览器输入ngrok提供的地址
echo    例如: https://abc123.ngrok.io
echo.

echo 💡 使用技巧:
echo    - 免费版每次重启地址会变
echo    - 付费版可以固定域名
echo    - 支持HTTPS，更安全
echo    - 有流量统计和日志
echo.

echo ⚠️  注意事项:
echo    - 免费版有连接数限制
echo    - 需要保持电脑和ngrok都运行
echo    - 网络断开需要重新启动
echo.

pause 