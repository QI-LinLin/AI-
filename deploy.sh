#!/bin/bash

# Running Hub API 部署脚本

set -e

echo "🚀 开始部署 Running Hub API 服务..."

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "⚠️  未找到.env文件，从示例文件创建..."
    cp env.example .env
    echo "📝 请编辑.env文件，设置你的RUNNING_HUB_API_KEY"
    echo "   然后重新运行此脚本"
    exit 1
fi

# 检查API密钥是否设置
source .env
if [ -z "$RUNNING_HUB_API_KEY" ] || [ "$RUNNING_HUB_API_KEY" = "your_api_key_here" ]; then
    echo "❌ 请在.env文件中设置有效的RUNNING_HUB_API_KEY"
    exit 1
fi

# 创建必要的目录
echo "📁 创建输出目录..."
mkdir -p outputs

# 构建并启动服务
echo "🔨 构建Docker镜像..."
docker-compose build

echo "🚀 启动服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo "✅ 服务启动成功!"
    echo ""
    echo "🌐 服务地址:"
    echo "   - API文档: http://localhost/api/"
    echo "   - 健康检查: http://localhost/health"
    echo "   - 同步生图: POST http://localhost/api/generate-sync"
    echo "   - 异步生图: POST http://localhost/api/generate"
    echo ""
    echo "📖 使用示例:"
    echo "   curl -X POST http://localhost/api/generate-sync \\"
    echo "        -H 'Content-Type: application/json' \\"
    echo "        -d '{\"prompt\": \"a beautiful sunset\"}'"
else
    echo "❌ 服务启动失败，请检查日志:"
    echo "   docker-compose logs"
    exit 1
fi

echo ""
echo "🎉 部署完成!" 