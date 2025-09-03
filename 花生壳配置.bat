@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   花生壳 内网穿透配置指南
echo ========================================
echo.

color 0A

echo 🌸 花生壳 - 国内稳定的内网穿透服务
echo.

echo 📋 配置步骤：
echo.

echo 1️⃣  注册花生壳账号
echo    访问: https://hsk.oray.com/
echo    注册免费账号
echo.

echo 2️⃣  下载花生壳客户端
echo    下载Windows客户端
echo    安装到电脑上
echo.

echo 3️⃣  登录客户端
echo    使用注册的账号登录
echo    进入控制面板
echo.

echo 4️⃣  添加内网穿透
echo    点击 "内网穿透"
echo    选择 "添加映射"
echo.

echo 5️⃣  配置映射规则
echo    应用名称: Running Hub 工作流
echo    内网主机: 192.168.1.10
echo    内网端口: 5001
echo    外网端口: 自动分配
echo    映射类型: HTTP
echo.

echo 6️⃣  启动映射
echo    点击 "确定" 创建映射
echo    启动映射服务
echo.

echo 7️⃣  获取外网地址
echo    映射成功后会显示:
echo    外网地址: http://abc123.花生壳.com
echo.

echo 8️⃣  启动本地服务
echo    python workflow_web_app.py
echo    确保本地服务正常运行
echo.

echo 9️⃣  手机访问测试
echo    手机浏览器访问花生壳提供的地址
echo.

echo 💡 优势:
echo    - 中文界面，操作简单
echo    - 国内服务器，速度较快
echo    - 支持固定域名
echo    - 有技术支持
echo.

echo 💰 费用说明:
echo    - 免费版: 1个映射，有流量限制
echo    - 专业版: 多个映射，无限流量
echo    - 企业版: 更多功能
echo.

pause 