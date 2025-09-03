# Running Hub 工作流 API 服务

基于你的自定义 ComfyUI 工作流的 AI 处理服务，支持人物一致性动作变换和双图人物一致性处理。

## 🎯 项目特色

- 🎨 **自定义工作流支持**：直接使用你在 Running Hub 账号中的工作流
- 👤 **人物一致性处理**：保持人物特征的同时进行动作变换
- 🔄 **双图融合技术**：基于两张图片的高级人物一致性处理
- 📱 **直观Web界面**：专业的工作流操作界面
- 🚀 **同步/异步处理**：支持实时和后台处理模式
- 📦 **一键部署**：Docker容器化部署

## 🏗️ 支持的工作流

### 1. 人物一致性动作变换
- **文件**: `Nano_Banana，人物一致性变换动作.json`
- **功能**: 保持人物特征一致性的情况下变换动作姿态
- **输入**: 单张人物图片 + 动作描述
- **应用场景**: 人物动作调整、姿态变换、表情修改

### 2. 双图人物一致性
- **文件**: `Nano-banana双图人物一致性.json`
- **功能**: 基于两张参考图片进行人物一致性处理
- **输入**: 两张图片 + 处理描述
- **应用场景**: 服装替换、场景融合、风格迁移

## 🚀 快速开始

### 1. 准备工作

确保你有：
- Running Hub 账号和 API 密钥
- Docker 和 Docker Compose
- 两个工作流 JSON 文件

### 2. 配置环境

```bash
# 复制环境变量文件
cp env.example .env

# 编辑 .env 文件，设置你的 API 密钥
RUNNING_HUB_API_KEY=your_actual_api_key_here
```

### 3. 放置工作流文件

将你的工作流文件放在项目根目录：
```
├── Nano_Banana，人物一致性变换动作.json
├── Nano-banana双图人物一致性.json
└── ...其他文件
```

### 4. 一键部署

```bash
# Windows
deploy-workflow.bat

# Linux/Mac (创建对应的 .sh 文件)
./deploy-workflow.sh
```

### 5. 开始使用

访问 http://localhost 打开工作流界面

## 📖 使用指南

### Web 界面使用

1. **选择工作流**：点击对应的标签页
2. **上传图片**：拖拽或点击上传图片文件
3. **填写描述**：输入处理描述和参数
4. **开始处理**：选择同步或异步模式
5. **下载结果**：处理完成后下载生成的图片

### API 调用示例

#### 人物动作变换

```bash
# 1. 上传图片
curl -X POST http://localhost/api/upload \
     -F "file=@person.jpg"

# 2. 运行工作流
curl -X POST http://localhost/api/workflow/character-action \
     -H 'Content-Type: application/json' \
     -d '{
       "image_filename": "uploaded_filename.jpg",
       "action_prompt": "让女人做比心的手势，人物一致性保持不变",
       "sync": true
     }'
```

#### 双图人物一致性

```bash
# 1. 上传两张图片
curl -X POST http://localhost/api/upload -F "file=@image1.jpg"
curl -X POST http://localhost/api/upload -F "file=@image2.jpg"

# 2. 运行工作流
curl -X POST http://localhost/api/workflow/dual-image-consistency \
     -H 'Content-Type: application/json' \
     -d '{
       "image1_filename": "image1_filename.jpg",
       "image2_filename": "image2_filename.jpg",
       "consistency_prompt": "让图二的模特穿上图一的冲锋衣保留服饰的细节",
       "sync": true
     }'
```

### Python SDK 使用

```python
from running_hub_workflow_client import RunningHubWorkflowClient

# 初始化客户端
client = RunningHubWorkflowClient(api_key="your_api_key")

# 人物动作变换
result_images = client.run_character_action_workflow(
    image_path="person.jpg",
    action_prompt="让女人做比心的手势，人物一致性保持不变",
    output_dir="results"
)

# 双图人物一致性
result_images = client.run_dual_image_consistency_workflow(
    image1_path="image1.jpg",
    image2_path="image2.jpg",
    consistency_prompt="让图二的模特穿上图一的冲锋衣保留服饰的细节",
    output_dir="results"
)
```

## 🔧 API 接口文档

### 基础接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/workflows` | GET | 获取可用工作流列表 |
| `/api/upload` | POST | 上传图片文件 |

### 工作流接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/workflow/character-action` | POST | 人物动作变换 |
| `/api/workflow/dual-image-consistency` | POST | 双图人物一致性 |
| `/api/status/{job_id}` | GET | 查询任务状态 |
| `/api/result/{job_id}` | GET | 获取任务结果 |
| `/api/download/{job_id}/{filename}` | GET | 下载生成图片 |

### 请求参数

#### 人物动作变换参数

```json
{
  "image_filename": "string",     // 必填：上传的图片文件名
  "action_prompt": "string",      // 必填：动作描述
  "seed": 12345,                  // 可选：随机种子
  "sync": true                    // 可选：是否同步执行
}
```

#### 双图一致性参数

```json
{
  "image1_filename": "string",    // 必填：第一张图片文件名
  "image2_filename": "string",    // 必填：第二张图片文件名
  "consistency_prompt": "string", // 必填：处理描述
  "seed": 12345,                  // 可选：随机种子
  "sync": true                    // 可选：是否同步执行
}
```

## 🎨 工作流详解

### 人物动作变换工作流

这个工作流基于 `RH_Nano_Banana_Image2Image` 节点，主要组件包括：

1. **LoadImage**: 加载输入的人物图片
2. **CR Prompt Text**: 处理动作描述提示词
3. **RH_Nano_Banana_Image2Image**: 核心处理节点
4. **ImageConcanate**: 图片拼接对比
5. **SaveImage**: 保存处理结果

**工作原理**：
- 保持人物的面部特征、服装、发型等关键特征
- 根据提示词调整人物的动作和姿态
- 生成前后对比图片

### 双图人物一致性工作流

这个工作流结合了多个高级节点，主要组件包括：

1. **LoadImage (×2)**: 加载两张参考图片
2. **Text Multiline**: 处理复杂的一致性描述
3. **RH_LLMAPI_NODE**: LLM 提示词优化
4. **ImageConcanate**: 图片拼接
5. **ImageScale**: 尺寸调整
6. **RH_Nano_Banana_Image2Image**: 核心处理
7. **SaveImage**: 保存结果

**工作原理**：
- 分析两张输入图片的特征
- 通过 LLM 优化处理提示词
- 实现服装、风格、场景的智能融合
- 保持人物的核心特征一致性

## 📊 性能优化

### 服务器配置建议

- **CPU**: 4核以上
- **内存**: 8GB以上
- **存储**: SSD 50GB以上
- **网络**: 稳定的网络连接

### 处理时间参考

| 工作流类型 | 图片尺寸 | 预估时间 |
|------------|----------|----------|
| 人物动作变换 | 1024×1024 | 2-5分钟 |
| 双图一致性 | 1024×1024 | 3-8分钟 |

### 优化建议

1. **图片预处理**: 建议上传 1024×1024 尺寸的图片
2. **批量处理**: 使用异步模式处理多个任务
3. **缓存策略**: 相同参数的任务会复用结果
4. **负载均衡**: 生产环境建议使用多实例部署

## 🔒 安全注意事项

1. **API 密钥保护**: 不要在代码中硬编码 API 密钥
2. **文件上传限制**: 限制上传文件大小和类型
3. **访问控制**: 在生产环境中添加认证机制
4. **数据清理**: 定期清理临时文件和缓存

## 🐛 故障排除

### 常见问题

1. **工作流文件未找到**
   - 确保工作流 JSON 文件在项目根目录
   - 检查文件名是否正确（包含中文字符）

2. **图片上传失败**
   - 检查图片格式是否支持（jpg, png, webp）
   - 确认图片大小不超过 16MB

3. **处理超时**
   - 检查 Running Hub 账户余额
   - 尝试使用更小尺寸的图片
   - 简化提示词描述

4. **服务无法启动**
   - 检查 Docker 是否正常运行
   - 确认端口 80 和 5001 未被占用
   - 查看日志：`docker-compose -f docker-compose-workflow.yml logs`

### 日志分析

```bash
# 查看服务日志
docker-compose -f docker-compose-workflow.yml logs -f

# 查看特定服务日志
docker-compose -f docker-compose-workflow.yml logs running-hub-workflow-api

# 查看错误日志
docker-compose -f docker-compose-workflow.yml logs | grep ERROR
```

## 🚧 扩展开发

### 添加新工作流

1. 将新的工作流 JSON 文件放入项目目录
2. 在 `running_hub_workflow_client.py` 中添加工作流定义
3. 在 `workflow_web_app.py` 中添加对应的 API 接口
4. 更新前端界面添加新的标签页

### 自定义节点支持

如果你的工作流使用了自定义节点，需要：

1. 确保 Running Hub 环境中已安装对应节点
2. 更新工作流参数映射逻辑
3. 测试工作流的兼容性

## 📞 技术支持

### 获取帮助

1. 查看详细文档：`WORKFLOW_README.md`
2. 运行测试脚本：`python workflow_example.py`
3. 检查日志文件：`docker-compose logs`
4. 访问 Running Hub 官方文档

### 联系方式

- Running Hub 官网：https://www.runninghub.ai/
- 技术交流群
- GitHub Issues

## 🎉 总结

这个 Running Hub 工作流 API 服务为你提供了：

✅ **完整的工作流支持**：直接使用你的自定义 ComfyUI 工作流
✅ **专业的处理能力**：人物一致性和双图融合技术
✅ **友好的用户界面**：Web 界面和 API 双重支持
✅ **灵活的部署方案**：Docker 容器化，支持多环境部署
✅ **丰富的扩展性**：易于添加新工作流和自定义功能

通过这个服务，你可以充分利用 Running Hub 平台的强大能力，为用户提供专业级的 AI 图像处理服务。

**开始你的 AI 工作流之旅吧！** 🚀✨ 