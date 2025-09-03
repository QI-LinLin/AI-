@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Running Hub 工作流服务 - 项目打包
echo ========================================
echo.

REM 设置颜色
color 0A

echo 📦 正在准备项目文件...
echo.

REM 检查必要文件
if not exist "workflow_web_app.py" (
    echo ❌ 错误：未找到 workflow_web_app.py
    pause
    exit /b 1
)

if not exist "running_hub_workflow_client.py" (
    echo ❌ 错误：未找到 running_hub_workflow_client.py
    pause
    exit /b 1
)

if not exist "Nano_Banana，人物一致性变换动作.json" (
    echo ❌ 错误：未找到工作流文件 Nano_Banana，人物一致性变换动作.json
    pause
    exit /b 1
)

if not exist "Nano-banana双图人物一致性.json" (
    echo ❌ 错误：未找到工作流文件 Nano-banana双图人物一致性.json
    pause
    exit /b 1
)

echo ✅ 核心文件检查完成
echo.

REM 创建临时目录
if exist "temp_deploy" rmdir /s /q "temp_deploy"
mkdir temp_deploy

echo 📋 复制项目文件到临时目录...

REM 复制核心文件
copy "workflow_web_app.py" "temp_deploy\" >nul
copy "running_hub_workflow_client.py" "temp_deploy\" >nul
copy "requirements.txt" "temp_deploy\" >nul
copy "Dockerfile" "temp_deploy\" >nul
copy "docker-compose-cloud.yml" "temp_deploy\" >nul
copy "nginx-cloud.conf" "temp_deploy\" >nul
copy "cloud-manager.sh" "temp_deploy\" >nul
copy "env.example" "temp_deploy\" >nul

REM 复制工作流文件
copy "Nano_Banana，人物一致性变换动作.json" "temp_deploy\" >nul
copy "Nano-banana双图人物一致性.json" "temp_deploy\" >nul

REM 复制静态文件
if exist "static" (
    xcopy "static" "temp_deploy\static\" /E /I /Q >nul
    echo ✅ 静态文件复制完成
)

echo ✅ 文件复制完成
echo.

echo 📊 项目文件清单：
echo ├── workflow_web_app.py          (Flask应用)
echo ├── running_hub_workflow_client.py (API客户端)
echo ├── requirements.txt             (Python依赖)
echo ├── Dockerfile                   (Docker镜像)
echo ├── docker-compose-cloud.yml     (Docker编排)
echo ├── nginx-cloud.conf             (Nginx配置)
echo ├── cloud-manager.sh             (管理脚本)
echo ├── env.example                  (环境变量模板)
echo ├── Nano_Banana，人物一致性变换动作.json
echo ├── Nano-banana双图人物一致性.json
echo └── static/                      (前端文件)
echo     └── workflow_index.html      (主界面)
echo.

echo 🌐 接下来的部署步骤：
echo.
echo 1️⃣  购买腾讯云服务器 (Ubuntu 20.04 LTS, 2核4G)
echo 2️⃣  配置安全组开放端口：22, 80, 443, 5001
echo 3️⃣  连接服务器：ssh ubuntu@你的服务器IP
echo 4️⃣  上传文件：
echo     scp -r temp_deploy/* ubuntu@你的服务器IP:/home/ubuntu/running-hub-workflow/
echo 5️⃣  在服务器执行：
echo     cd /home/ubuntu/running-hub-workflow
echo     chmod +x cloud-manager.sh
echo     ./cloud-manager.sh setup
echo 6️⃣  配置环境变量：
echo     nano .env  (设置你的RUNNING_HUB_API_KEY)
echo 7️⃣  启动服务：
echo     ./cloud-manager.sh start
echo 8️⃣  访问测试：
echo     http://你的服务器IP
echo.

set /p server_ip="💡 请输入你的腾讯云服务器IP地址 (回车跳过): "

if not "%server_ip%"=="" (
    echo.
    echo 🚀 快速上传命令：
    echo scp -r temp_deploy/* ubuntu@%server_ip%:/home/ubuntu/running-hub-workflow/
    echo.
    echo 📱 部署完成后访问地址：
    echo 桌面端：http://%server_ip%
    echo 手机端：http://%server_ip%
    echo.
)

echo 📖 详细部署指南请查看：腾讯云部署指南.md
echo.
echo ✅ 项目打包完成！文件已准备在 temp_deploy 目录中
echo.
pause 