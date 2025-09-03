# Running Hub 工作流服务 - 腾讯云部署指南

## 🌐 腾讯云服务器部署完整指南

本指南将帮你在腾讯云服务器上部署 Running Hub 工作流服务，并确保手机端也能正常使用。

## 📋 准备工作

### 1. 腾讯云服务器要求

**推荐配置**：
- **CPU**: 2核以上
- **内存**: 4GB以上
- **硬盘**: 50GB以上 SSD
- **带宽**: 5Mbps以上
- **系统**: Ubuntu 20.04 LTS 或 Ubuntu 22.04 LTS

**最低配置**：
- **CPU**: 1核
- **内存**: 2GB
- **硬盘**: 20GB SSD
- **带宽**: 3Mbps

### 2. 域名配置（可选但推荐）

如果你有域名，建议配置域名解析：
- 在腾讯云DNS或其他DNS服务商添加A记录
- 将域名指向你的服务器IP地址

## 🚀 快速部署

### 步骤1: 购买和配置腾讯云服务器

1. **购买服务器**
   - 登录腾讯云控制台
   - 选择云服务器CVM
   - 选择Ubuntu 20.04 LTS系统
   - 配置安全组开放端口：22, 80, 443

2. **连接服务器**
   ```bash
   ssh ubuntu@your_server_ip
   ```

### 步骤2: 环境初始化

1. **下载部署脚本**
   ```bash
   # 创建项目目录
   mkdir -p /home/ubuntu/running-hub-workflow
   cd /home/ubuntu/running-hub-workflow
   
   # 下载管理脚本
   wget https://your-repo/cloud-manager.sh
   chmod +x cloud-manager.sh
   
   # 初始化环境
   ./cloud-manager.sh setup
   ```

2. **重新登录**（重要！）
   ```bash
   # 退出当前会话
   exit
   
   # 重新连接以应用Docker用户组权限
   ssh ubuntu@your_server_ip
   ```

### 步骤3: 上传项目文件

1. **上传方式1: 使用scp**
   ```bash
   # 在本地执行
   scp -r ./* ubuntu@your_server_ip:/home/ubuntu/running-hub-workflow/
   ```

2. **上传方式2: 使用git**
   ```bash
   # 在服务器执行
   cd /home/ubuntu/running-hub-workflow
   git clone your-repo-url .
   ```

3. **确保工作流文件存在**
   ```bash
   ls -la *.json
   # 应该看到：
   # Nano_Banana，人物一致性变换动作.json
   # Nano-banana双图人物一致性.json
   ```

### 步骤4: 配置环境变量

```bash
cd /home/ubuntu/running-hub-workflow

# 复制环境变量模板
cp env.example .env

# 编辑配置文件
nano .env
```

**配置内容**：
```env
# Running Hub API配置
RUNNING_HUB_API_KEY=your_actual_api_key_here

# 服务配置
PORT=5001
DEBUG=False
SERVER_IP=your_server_ip

# SSL配置（如果有域名）
DOMAIN=your-domain.com
EMAIL=your-email@example.com
```

### 步骤5: 启动服务

```bash
# 启动服务
./cloud-manager.sh start

# 查看服务状态
./cloud-manager.sh status
```

### 步骤6: 配置SSL（可选）

如果你有域名，可以配置HTTPS：

```bash
# 配置SSL证书
./cloud-manager.sh ssl
```

## 📱 手机端访问配置

### 1. 确保防火墙配置正确

```bash
# 检查防火墙状态
sudo ufw status

# 应该显示：
# 22/tcp     ALLOW       Anywhere
# 80/tcp     ALLOW       Anywhere  
# 443/tcp    ALLOW       Anywhere
```

### 2. 腾讯云安全组配置

在腾讯云控制台配置安全组：
- 入站规则添加：
  - HTTP (80端口) - 来源：0.0.0.0/0
  - HTTPS (443端口) - 来源：0.0.0.0/0
  - SSH (22端口) - 来源：你的IP

### 3. 手机端访问测试

```bash
# 获取服务器IP
curl http://checkip.amazonaws.com/

# 测试访问
curl http://your_server_ip/health
```

**手机访问地址**：
- HTTP: `http://your_server_ip`
- HTTPS: `https://your-domain.com` (如果配置了域名)

## 🔧 服务管理

### 常用管理命令

```bash
cd /home/ubuntu/running-hub-workflow

# 查看帮助
./cloud-manager.sh help

# 启动服务
./cloud-manager.sh start

# 停止服务
./cloud-manager.sh stop

# 重启服务
./cloud-manager.sh restart

# 查看状态
./cloud-manager.sh status

# 查看日志
./cloud-manager.sh logs

# 实时监控
./cloud-manager.sh monitor

# 备份数据
./cloud-manager.sh backup

# 清理临时文件
./cloud-manager.sh clean
```

### 服务监控

```bash
# 实时监控服务状态
./cloud-manager.sh monitor

# 查看详细日志
./cloud-manager.sh logs -f
```

## 📊 性能优化

### 1. 系统优化

```bash
# 优化系统参数
echo 'vm.swappiness=10' | sudo tee -a /etc/sysctl.conf
echo 'net.core.rmem_max=134217728' | sudo tee -a /etc/sysctl.conf
echo 'net.core.wmem_max=134217728' | sudo tee -a /etc/sysctl.conf

# 应用配置
sudo sysctl -p
```

### 2. Docker优化

```bash
# 配置Docker日志轮转
sudo tee /etc/docker/daemon.json > /dev/null <<EOF
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

# 重启Docker
sudo systemctl restart docker
```

### 3. Nginx优化

编辑 `nginx-cloud.conf` 添加性能优化配置：

```nginx
# 在http块中添加
worker_processes auto;
worker_connections 2048;

# 启用HTTP/2
listen 443 ssl http2;

# 启用缓存
proxy_cache_path /tmp/nginx_cache levels=1:2 keys_zone=my_cache:10m max_size=1g inactive=60m;
proxy_cache my_cache;
proxy_cache_valid 200 302 10m;
proxy_cache_valid 404 1m;
```

## 🔒 安全配置

### 1. 基础安全

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 配置自动安全更新
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades

# 配置fail2ban防暴力破解
sudo apt install fail2ban
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 2. SSH安全

```bash
# 编辑SSH配置
sudo nano /etc/ssh/sshd_config

# 修改以下配置：
# Port 2222  # 更改默认端口
# PermitRootLogin no
# PasswordAuthentication no  # 如果使用密钥登录
# MaxAuthTries 3

# 重启SSH服务
sudo systemctl restart sshd
```

### 3. 防火墙配置

```bash
# 配置更严格的防火墙规则
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 2222/tcp  # SSH端口
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw --force enable
```

## 📱 手机端优化

### 1. 响应式设计

服务已包含手机端优化的界面：
- 触摸友好的按钮设计
- 适配不同屏幕尺寸
- 优化的文件上传体验
- 防止页面缩放

### 2. 网络优化

```bash
# 启用Gzip压缩
# 已在nginx-cloud.conf中配置

# 启用浏览器缓存
# 已在nginx-cloud.conf中配置静态资源缓存
```

### 3. 移动端访问测试

在手机浏览器中测试以下功能：
- [ ] 页面正常加载
- [ ] 图片上传功能
- [ ] 工作流处理
- [ ] 结果下载
- [ ] 界面响应性

## 🔄 自动化部署

### 1. 创建部署脚本

```bash
# 创建自动部署脚本
cat > auto-deploy.sh << 'EOF'
#!/bin/bash
set -e

echo "🚀 开始自动部署..."

# 拉取最新代码
git pull origin main

# 重新构建服务
./cloud-manager.sh update

# 验证部署
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo "✅ 部署成功！"
else
    echo "❌ 部署失败！"
    exit 1
fi
EOF

chmod +x auto-deploy.sh
```

### 2. 设置定时任务

```bash
# 编辑定时任务
crontab -e

# 添加以下内容（每天凌晨2点自动备份）
0 2 * * * /home/ubuntu/running-hub-workflow/cloud-manager.sh backup

# 每周日凌晨3点清理临时文件
0 3 * * 0 /home/ubuntu/running-hub-workflow/cloud-manager.sh clean
```

## 📊 监控和告警

### 1. 系统监控

```bash
# 安装htop监控工具
sudo apt install htop

# 查看系统资源
htop
```

### 2. 服务监控

```bash
# 实时监控服务
./cloud-manager.sh monitor

# 检查服务健康状态
curl http://localhost/health
```

### 3. 日志监控

```bash
# 查看应用日志
./cloud-manager.sh logs

# 查看系统日志
sudo journalctl -u docker -f

# 查看Nginx日志
sudo tail -f /var/log/nginx/access.log
```

## 🐛 故障排除

### 常见问题及解决方案

#### 1. 服务无法启动

**问题**: Docker容器启动失败
```bash
# 检查Docker状态
sudo systemctl status docker

# 重启Docker
sudo systemctl restart docker

# 查看容器日志
docker-compose -f docker-compose-cloud.yml logs
```

#### 2. 无法访问服务

**问题**: 手机端无法访问
```bash
# 检查防火墙
sudo ufw status

# 检查端口监听
sudo netstat -tlnp | grep :80

# 检查腾讯云安全组配置
```

#### 3. SSL证书问题

**问题**: HTTPS访问失败
```bash
# 检查证书状态
sudo certbot certificates

# 重新申请证书
sudo certbot renew --dry-run

# 检查域名解析
nslookup your-domain.com
```

#### 4. 性能问题

**问题**: 处理速度慢
```bash
# 检查系统资源
./cloud-manager.sh status

# 检查网络连接
ping api.runninghub.ai

# 优化Docker资源限制
```

### 日志分析

```bash
# 查看错误日志
./cloud-manager.sh logs | grep ERROR

# 查看访问日志
sudo tail -f /var/log/nginx/access.log

# 查看系统日志
sudo journalctl -xe
```

## 📞 技术支持

### 获取帮助

1. **查看日志**
   ```bash
   ./cloud-manager.sh logs
   ```

2. **检查服务状态**
   ```bash
   ./cloud-manager.sh status
   ```

3. **重启服务**
   ```bash
   ./cloud-manager.sh restart
   ```

### 联系方式

- 腾讯云技术支持
- Running Hub官方文档
- 项目GitHub Issues

## 🎉 部署完成

恭喜！你已经成功在腾讯云服务器上部署了Running Hub工作流服务。

### 访问地址

- **桌面端**: `http://your_server_ip` 或 `https://your-domain.com`
- **手机端**: 同上，已优化移动端体验

### 功能验证

1. ✅ 访问Web界面
2. ✅ 上传图片测试
3. ✅ 运行工作流
4. ✅ 下载结果
5. ✅ 手机端兼容性

**开始享受你的AI工作流服务吧！** 🚀✨ 