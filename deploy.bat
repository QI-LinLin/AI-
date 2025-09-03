@echo off
REM Running Hub API 部署脚本 (Windows版本)

echo 🚀 开始部署 Running Hub API 服务...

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

REM 创建必要的目录
echo 📁 创建输出目录...
if not exist "outputs" mkdir outputs

REM 构建并启动服务
echo 🔨 构建Docker镜像...
docker-compose build

echo 🚀 启动服务...
docker-compose up -d

REM 等待服务启动
echo ⏳ 等待服务启动...
timeout /t 10 /nobreak >nul

REM 检查服务状态
echo 🔍 检查服务状态...
curl -f http://localhost/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 服务启动成功!
    echo.
    echo 🌐 服务地址:
    echo    - API文档: http://localhost/api/
    echo    - 健康检查: http://localhost/health
    echo    - 同步生图: POST http://localhost/api/generate-sync
    echo    - 异步生图: POST http://localhost/api/generate
    echo.
    echo 📖 使用示例:
    echo    curl -X POST http://localhost/api/generate-sync ^
    echo         -H "Content-Type: application/json" ^
    echo         -d "{\"prompt\": \"a beautiful sunset\"}"
) else (
    echo ❌ 服务启动失败，请检查日志:
    echo    docker-compose logs
    pause
    exit /b 1
)

echo.
echo 🎉 部署完成!
pause 