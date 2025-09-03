@echo off
REM Running Hub 工作流 API 部署脚本 (Windows版本)

echo 🚀 开始部署 Running Hub 工作流 API 服务...

REM 检查Docker是否安装
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker未安装，请先安装Docker Desktop
    pause
    exit /b 1
)

REM 检查Docker Compose是否安装
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose未安装，请先安装Docker Compose
    pause
    exit /b 1
)

REM 检查环境变量文件
if not exist ".env" (
    echo ⚠️  未找到.env文件，从示例文件创建...
    copy env.example .env
    echo 📝 请编辑.env文件，设置你的RUNNING_HUB_API_KEY
    echo    然后重新运行此脚本
    pause
    exit /b 1
)

REM 检查工作流文件
if not exist "Nano_Banana，人物一致性变换动作.json" (
    echo ❌ 未找到工作流文件: Nano_Banana，人物一致性变换动作.json
    echo    请确保工作流文件在当前目录
    pause
    exit /b 1
)

if not exist "Nano-banana双图人物一致性.json" (
    echo ❌ 未找到工作流文件: Nano-banana双图人物一致性.json
    echo    请确保工作流文件在当前目录
    pause
    exit /b 1
)

REM 创建必要的目录
echo 📁 创建必要目录...
if not exist "uploads" mkdir uploads
if not exist "outputs" mkdir outputs

REM 构建并启动服务
echo 🔨 构建Docker镜像...
docker-compose -f docker-compose-workflow.yml build

echo 🚀 启动工作流服务...
docker-compose -f docker-compose-workflow.yml up -d

REM 等待服务启动
echo ⏳ 等待服务启动...
timeout /t 15 /nobreak >nul

REM 检查服务状态
echo 🔍 检查服务状态...
curl -f http://localhost/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 工作流服务启动成功!
    echo.
    echo 🌐 服务地址:
    echo    - 工作流界面: http://localhost
    echo    - API文档: http://localhost/api/
    echo    - 健康检查: http://localhost/health
    echo.
    echo 🎨 可用工作流:
    echo    - 人物动作变换: 保持人物一致性的动作变换
    echo    - 双图人物一致性: 基于两张图片的人物一致性处理
    echo.
    echo 📖 使用方法:
    echo    1. 访问 http://localhost 打开工作流界面
    echo    2. 选择对应的工作流标签页
    echo    3. 上传图片并填写描述
    echo    4. 点击开始处理
) else (
    echo ❌ 服务启动失败，请检查日志:
    echo    docker-compose -f docker-compose-workflow.yml logs
    pause
    exit /b 1
)

echo.
echo 🎉 工作流服务部署完成!
echo 💡 提示: 确保你的Running Hub账户有足够的余额来运行工作流
pause 