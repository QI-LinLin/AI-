# Running Hub AI生图API服务

基于Running Hub平台的AI生图API服务，提供简单易用的文本生图接口。

## 🌟 特性

- 🎨 **多模型支持**: 支持Flux、Stable Diffusion等主流AI生图模型
- 🚀 **异步处理**: 支持异步任务处理，适合大批量生图需求
- ⚡ **同步接口**: 提供同步生图接口，适合实时应用
- 🔧 **参数丰富**: 支持详细的生图参数配置
- 📦 **容器化部署**: 基于Docker的一键部署
- 🌐 **RESTful API**: 标准的REST API接口
- 📊 **任务管理**: 完整的任务状态跟踪和管理

## 🏗️ 架构设计

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   用户应用      │────│   Nginx代理     │────│   Flask API     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
                                               ┌─────────────────┐
                                               │ Running Hub API │
                                               └─────────────────┘
```

## 🚀 快速开始

### 1. 获取Running Hub API密钥

1. 访问 [Running Hub官网](https://www.runninghub.ai/)
2. 注册账号并登录
3. 在用户中心获取API密钥

### 2. 克隆项目

```bash
git clone <repository-url>
cd running-hub-api
```

### 3. 配置环境

```bash
# 复制环境变量文件
cp env.example .env

# 编辑.env文件，设置你的API密钥
nano .env
```

在`.env`文件中设置：
```env
RUNNING_HUB_API_KEY=your_actual_api_key_here
```

### 4. 一键部署

```bash
# 给部署脚本执行权限
chmod +x deploy.sh

# 运行部署脚本
./deploy.sh
```

### 5. 测试服务

```bash
# 健康检查
curl http://localhost/health

# 同步生图测试
curl -X POST http://localhost/api/generate-sync \
     -H 'Content-Type: application/json' \
     -d '{"prompt": "a beautiful sunset over mountains"}'
```

## 📖 API文档

### 基础信息

- **基础URL**: `http://localhost`
- **Content-Type**: `application/json`

### 接口列表

#### 1. 健康检查

```http
GET /health
```

**响应示例**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00",
  "service": "Running Hub API Service"
}
```

#### 2. 获取可用模型

```http
GET /api/models
```

**响应示例**:
```json
{
  "success": true,
  "models": [
    {
      "name": "flux-dev",
      "description": "Flux Dev model for high-quality image generation"
    }
  ]
}
```

#### 3. 同步生图（推荐）

```http
POST /api/generate-sync
```

**请求参数**:
```json
{
  "prompt": "a beautiful sunset over mountains",
  "model": "flux-dev",
  "width": 1024,
  "height": 1024,
  "steps": 20,
  "cfg_scale": 7.5,
  "seed": 12345,
  "negative_prompt": "blurry, low quality"
}
```

**响应示例**:
```json
{
  "success": true,
  "job_id": "uuid-string",
  "images": ["generated_image_1.png"],
  "download_urls": ["/api/download/uuid-string/generated_image_1.png"],
  "message": "成功生成1张图片"
}
```

#### 4. 异步生图

**创建任务**:
```http
POST /api/generate
```

**查询状态**:
```http
GET /api/status/{job_id}
```

**获取结果**:
```http
GET /api/result/{job_id}
```

#### 5. 下载图片

```http
GET /api/download/{job_id}/{filename}
```

#### 6. 任务列表

```http
GET /api/jobs
```

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `RUNNING_HUB_API_KEY` | Running Hub API密钥 | 必填 |
| `PORT` | 服务端口 | 5000 |
| `DEBUG` | 调试模式 | False |
| `LOG_LEVEL` | 日志级别 | INFO |

### 生图参数

| 参数名 | 类型 | 说明 | 默认值 |
|--------|------|------|--------|
| `prompt` | string | 正向提示词 | 必填 |
| `model` | string | 模型名称 | flux-dev |
| `width` | int | 图片宽度 | 1024 |
| `height` | int | 图片高度 | 1024 |
| `steps` | int | 推理步数 | 20 |
| `cfg_scale` | float | CFG引导强度 | 7.5 |
| `seed` | int | 随机种子 | 随机 |
| `negative_prompt` | string | 负向提示词 | 空 |

## 🛠️ 开发指南

### 本地开发

```bash
# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export RUNNING_HUB_API_KEY=your_api_key

# 启动开发服务器
python web_app.py
```

### 代码结构

```
├── running_hub_client.py    # Running Hub API客户端
├── web_app.py              # Flask Web应用
├── example_usage.py        # 使用示例
├── requirements.txt        # Python依赖
├── Dockerfile             # Docker镜像构建
├── docker-compose.yml     # Docker Compose配置
├── nginx.conf            # Nginx配置
├── deploy.sh            # 部署脚本
└── README.md           # 项目文档
```

### 扩展功能

你可以通过修改`running_hub_client.py`来添加更多功能：

- 支持更多模型
- 添加图片预处理
- 实现批量生图
- 添加结果后处理

## 🐳 Docker部署

### 构建镜像

```bash
docker build -t running-hub-api .
```

### 运行容器

```bash
docker run -d \
  --name running-hub-api \
  -p 5000:5000 \
  -e RUNNING_HUB_API_KEY=your_api_key \
  -v $(pwd)/outputs:/app/outputs \
  running-hub-api
```

### 使用Docker Compose

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 📊 监控和日志

### 查看服务状态

```bash
# 查看容器状态
docker-compose ps

# 查看服务日志
docker-compose logs running-hub-api

# 实时查看日志
docker-compose logs -f running-hub-api
```

### 健康检查

服务提供了健康检查接口，可以用于监控：

```bash
curl http://localhost/health
```

## 🔒 安全注意事项

1. **API密钥保护**: 不要在代码中硬编码API密钥
2. **访问控制**: 在生产环境中添加认证和授权
3. **HTTPS**: 在生产环境中使用HTTPS
4. **资源限制**: 设置合适的请求频率限制

## 🐛 故障排除

### 常见问题

1. **服务启动失败**
   - 检查API密钥是否正确设置
   - 查看Docker日志：`docker-compose logs`

2. **生图失败**
   - 检查Running Hub账户余额
   - 验证提示词是否符合要求

3. **图片下载失败**
   - 检查outputs目录权限
   - 确认任务已完成

### 日志分析

```bash
# 查看详细错误日志
docker-compose logs running-hub-api | grep ERROR

# 查看API请求日志
docker-compose logs nginx | grep POST
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 📄 许可证

MIT License

## 📞 支持

如有问题，请：

1. 查看本文档的故障排除部分
2. 提交GitHub Issue
3. 联系Running Hub官方支持

---

**享受AI生图的乐趣！** 🎨✨ 