# 🚀 无域名部署指南 - Running Hub工作流服务

## 🎯 部署方案总览

### 方案1：使用免费二级域名（推荐新手）
- **Vercel**: 获得 `https://your-site.vercel.app`
- **Netlify**: 获得 `https://your-site.netlify.app`  
- **Cloudflare Pages**: 获得 `https://your-project.pages.dev`

### 方案2：使用现有EdgeOne部署（最简单）
- **当前可用**: https://linguiqi-7oq1n0qasv.edgeone.run
- **无需配置**: 直接使用即可

### 方案3：本地部署 + 内网穿透（适合开发测试）
- **ngrok**: 获得临时公网地址
- **localtunnel**: 最简单的免费方案

## 🌟 方案一：Vercel部署（推荐）

### 步骤1：安装Vercel CLI
```bash
# 安装Node.js (如果还没有)
# 下载: https://nodejs.org/

# 安装Vercel CLI
npm install -g vercel
```

### 步骤2：准备部署文件
```bash
# 确保workflow_deploy目录包含：
# - app.py (Flask应用)
# - requirements.txt (依赖)
# - static/ (静态文件)
# - start.py (启动脚本)
```

### 步骤3：部署到Vercel
```bash
cd workflow_deploy

# 创建vercel.json配置文件
echo '{
  "version": 2,
  "builds": [
    {
      "src": "app.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "app.py"
    }
  ]
}' > vercel.json

# 部署
vercel

# 按提示操作：
# - 登录Vercel账号
# - 选择项目名称
# - 确认部署目录
# - 等待部署完成
```

### 步骤4：获得免费域名
部署完成后，您将获得：
- **生产环境**: `https://your-project-name.vercel.app`
- **预览环境**: `https://your-project-name-git-main.vercel.app`

## 🌟 方案二：Netlify部署

### 步骤1：安装Netlify CLI
```bash
npm install -g netlify-cli
```

### 步骤2：部署项目
```bash
cd workflow_deploy

# 创建netlify.toml配置文件
echo '[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200

[build]
  publish = "static"
  command = "echo \"Static site ready\""
' > netlify.toml

# 部署
netlify deploy --prod
```

### 步骤3：获得免费域名
- **主域名**: `https://your-site-name.netlify.app`
- **随机域名**: `https://random-name.netlify.app`

## 🌟 方案三：本地部署 + 内网穿透

### 步骤1：本地启动服务
```bash
cd workflow_deploy

# 设置环境变量
$env:RUNNING_HUB_API_KEY="279f80b524c440b0bfd3957d09119901"
$env:PORT="5000"

# 启动服务
python start.py
```

### 步骤2：使用ngrok穿透（推荐）
```bash
# 1. 下载ngrok: https://ngrok.com/
# 2. 注册账号获取authtoken
# 3. 配置token
ngrok authtoken 你的token

# 4. 启动穿透（新开命令行窗口）
ngrok http 5000

# 5. 获得公网地址
# 例如: https://abc123.ngrok.io
```

### 步骤3：使用localtunnel（最简单）
```bash
# 安装
npm install -g localtunnel

# 启动穿透
lt --port 5000

# 获得地址: https://abc-123.loca.lt
```

## 🎯 推荐部署流程

### 新手用户（推荐）：
1. **选择Vercel部署**
2. **按步骤操作**
3. **获得免费域名**
4. **分享给用户使用**

### 快速测试：
1. **使用现有EdgeOne部署**
2. **直接访问**: https://linguiqi-7oq1n0qasv.edgeone.run

### 开发测试：
1. **本地启动服务**
2. **使用ngrok穿透**
3. **获得临时公网地址**

## 📱 移动端访问

所有部署方案都支持移动端：
- **自动响应式设计**
- **触摸优化界面**
- **支持手机拍照上传**

## 🔧 常见问题解决

### 问题1：部署失败
```bash
# 检查依赖
pip install -r requirements.txt

# 检查文件结构
dir workflow_deploy
```

### 问题2：服务无法启动
```bash
# 检查端口占用
netstat -an | findstr :5000

# 检查Python版本
python --version
```

### 问题3：内网穿透失败
```bash
# 检查防火墙设置
# 确保本地服务正常运行
# 尝试更换端口
```

## 📊 方案对比表

| 方案 | 免费额度 | 稳定性 | 速度 | 配置难度 | 推荐指数 |
|------|----------|--------|------|----------|----------|
| Vercel | 无限 | 高 | 快 | 简单 | ⭐⭐⭐⭐⭐ |
| Netlify | 无限 | 高 | 快 | 简单 | ⭐⭐⭐⭐⭐ |
| EdgeOne | 有限 | 高 | 快 | 无需配置 | ⭐⭐⭐⭐ |
| ngrok | 有限制 | 高 | 快 | 简单 | ⭐⭐⭐⭐ |
| localtunnel | 无限 | 中 | 慢 | 最简单 | ⭐⭐⭐ |

## 🎉 总结

**推荐新手使用Vercel部署**：
- ✅ 完全免费
- ✅ 配置简单
- ✅ 自动HTTPS
- ✅ 全球CDN
- ✅ 获得专业域名

**快速使用现有部署**：
- ✅ 无需配置
- ✅ 立即可用
- ✅ 功能完整

选择适合您的方案，开始部署吧！🚀 