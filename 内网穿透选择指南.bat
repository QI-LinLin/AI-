@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   内网穿透方案选择指南
echo ========================================
echo.

color 0F

echo 🌐 让你的本地服务通过手机4G/5G访问
echo.

echo 📊 方案对比表:
echo.
echo ┌─────────────┬──────────┬──────────┬──────────┬──────────┐
echo │    方案     │   费用   │  稳定性  │   速度   │ 配置难度 │
echo ├─────────────┼──────────┼──────────┼──────────┼──────────┤
echo │   ngrok     │ 免费/付费│    高    │    快    │   简单   │
echo │   花生壳    │ 免费/付费│    中    │    中    │   简单   │
echo │ localtunnel │   免费   │    低    │    慢    │  最简单  │
echo │     frp     │   免费   │    高    │    快    │   复杂   │
echo └─────────────┴──────────┴──────────┴──────────┴──────────┘
echo.

echo 🎯 推荐选择:
echo.

echo 🥇 首次尝试 - localtunnel
echo    ✅ 完全免费，无需注册
echo    ✅ 一条命令启动
echo    ❌ 稳定性一般
echo    💡 适合: 快速测试
echo.

echo 🥈 日常使用 - ngrok
echo    ✅ 稳定性最高
echo    ✅ 支持HTTPS
echo    ✅ 有详细日志
echo    ❌ 免费版有限制
echo    💡 适合: 经常使用
echo.

echo 🥉 国内用户 - 花生壳
echo    ✅ 中文界面
echo    ✅ 国内服务器
echo    ✅ 技术支持
echo    ❌ 需要付费获得更好体验
echo    💡 适合: 商业用途
echo.

echo 🚀 快速开始建议:
echo.

echo 第1步: 先试试 localtunnel (5分钟)
echo    1. 安装Node.js
echo    2. npm install -g localtunnel  
echo    3. python workflow_web_app.py
echo    4. lt --port 5001
echo    5. 手机访问显示的地址
echo.

echo 第2步: 如果满意，升级到 ngrok (10分钟)
echo    1. 注册ngrok账号
echo    2. 下载ngrok客户端
echo    3. 配置authtoken
echo    4. ngrok http 5001
echo    5. 获得更稳定的访问
echo.

echo 🔧 选择哪个配置脚本:
echo    A. ngrok配置.bat     - 最稳定方案
echo    B. 花生壳配置.bat    - 国内用户方案  
echo    C. localtunnel配置.bat - 快速测试方案
echo.

set /p choice="请选择要查看的配置 (A/B/C): "

if /i "%choice%"=="A" (
    echo.
    echo 🚀 启动 ngrok 配置指南...
    call ngrok配置.bat
) else if /i "%choice%"=="B" (
    echo.
    echo 🌸 启动花生壳配置指南...
    call 花生壳配置.bat
) else if /i "%choice%"=="C" (
    echo.
    echo ⚡ 启动 localtunnel 配置指南...
    call localtunnel配置.bat
) else (
    echo.
    echo 💡 你可以手动运行对应的配置脚本:
    echo    - ngrok配置.bat
    echo    - 花生壳配置.bat  
    echo    - localtunnel配置.bat
)

echo.
pause 