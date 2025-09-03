# mhsjlgq.top 域名部署指南

## 🎯 部署方案选择

### 方案一：Cloudflare Pages + 自定义域名（推荐）

#### 步骤1：域名DNS托管
1. 登录 [Cloudflare](https://www.cloudflare.com)
2. 添加站点：`mhsjlgq.top`
3. 修改域名注册商的NS记录为Cloudflare提供的NS

#### 步骤2：部署到Cloudflare Pages
1. 进入Cloudflare Pages
2. 创建新项目
3. 上传工作流部署包文件
4. 配置自定义域名

#### 步骤3：配置CNAME记录
```
类型: CNAME
名称: @（或www）
目标: your-project.pages.dev
```

### 方案二：使用优化CDN（适合香港域名）

基于GitHub项目 `enhanced-FaaS-in-China` 的优化方案：

#### 当前EdgeOne部署 + CNAME优化
```
类型: CNAME  
名称: @
目标: cf-cname.xingpingcn.top
```

这将优化您现有部署的国内访问速度。

### 方案三：Vercel + 自定义域名

#### 步骤1：Vercel部署
1. 登录 [Vercel](https://vercel.com)
2. 导入项目或上传文件
3. 部署完成

#### 步骤2：添加自定义域名
1. 在Vercel项目设置中添加域名：`mhsjlgq.top`
2. 配置DNS记录：
```
类型: CNAME
名称: @
目标: vercel-cname.xingpingcn.top
```

## 🚀 推荐操作步骤

### 立即可用方案：
1. **保持当前EdgeOne部署**
2. **优化DNS解析**：
   - 登录您的域名DNS管理面板
   - 添加CNAME记录：
     ```
     类型: CNAME
     名称: @（或您想要的子域名）
     目标: linguiqi-7oq1n0qasv.edgeone.run
     TTL: 300
     ```

### 长期优化方案：
1. **使用Cloudflare托管DNS**
2. **部署到Cloudflare Pages**
3. **启用CDN和安全防护**

## 📋 DNS配置示例

### 基础配置
```
# 主域名指向工作流服务
@ CNAME linguiqi-7oq1n0qasv.edgeone.run

# www子域名
www CNAME linguiqi-7oq1n0qasv.edgeone.run

# API子域名（如需要）
api CNAME linguiqi-7oq1n0qasv.edgeone.run
```

### 优化配置（使用CDN加速）
```
# 使用优化的CNAME（提升国内访问速度）
@ CNAME cf-cname.xingpingcn.top
www CNAME cf-cname.xingpingcn.top
```

## ⚠️ 注意事项

1. **SSL证书**：确保目标服务支持您的域名SSL
2. **DNS传播**：DNS更改需要24-48小时全球生效
3. **备案问题**：香港域名无需ICP备案，但建议使用海外CDN
4. **访问速度**：建议使用CDN优化国内访问

## 🔧 技术支持

如需要技术支持，可以：
1. 检查DNS解析：`nslookup mhsjlgq.top`
2. 测试访问速度：使用多个测速网站
3. 监控服务状态：设置uptime监控

## 📞 联系方式

- 域名管理：登录您的域名注册商控制面板
- DNS服务：推荐使用Cloudflare或华为云DNS
- CDN服务：Cloudflare、又拍云等 