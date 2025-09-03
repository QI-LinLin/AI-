#!/bin/bash

# Running Hub 工作流服务 - 腾讯云管理脚本

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PROJECT_DIR="/home/$USER/running-hub-workflow"

show_help() {
    echo -e "${BLUE}Running Hub 工作流服务管理脚本${NC}"
    echo ""
    echo "使用方法: $0 [命令]"
    echo ""
    echo "可用命令:"
    echo "  setup     - 初始化服务器环境"
    echo "  start     - 启动服务"
    echo "  stop      - 停止服务"
    echo "  restart   - 重启服务"
    echo "  status    - 查看服务状态"
    echo "  logs      - 查看服务日志"
    echo "  update    - 更新服务"
    echo "  ssl       - 配置SSL证书"
    echo "  backup    - 备份数据"
    echo "  clean     - 清理临时文件"
    echo "  monitor   - 监控服务状态"
    echo "  help      - 显示帮助信息"
}

setup_environment() {
    echo -e "${YELLOW}🚀 初始化腾讯云服务器环境...${NC}"
    
    # 检查是否为root用户
    if [[ $EUID -eq 0 ]]; then
       echo -e "${RED}请不要使用root用户运行此脚本${NC}"
       exit 1
    fi
    
    # 获取服务器IP
    SERVER_IP=$(curl -s http://checkip.amazonaws.com/ || curl -s http://ipinfo.io/ip)
    echo -e "${BLUE}服务器外网IP: ${SERVER_IP}${NC}"
    
    # 更新系统
    echo -e "${YELLOW}📦 更新系统...${NC}"
    sudo apt update && sudo apt upgrade -y
    
    # 安装基础软件
    sudo apt install -y curl wget git vim htop ufw nginx certbot python3-certbot-nginx
    
    # 安装Docker
    if ! command -v docker &> /dev/null; then
        echo -e "${YELLOW}🐳 安装Docker...${NC}"
        curl -fsSL https://get.docker.com -o get-docker.sh
        sudo sh get-docker.sh
        sudo usermod -aG docker $USER
        rm get-docker.sh
    fi
    
    # 安装Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${YELLOW}📦 安装Docker Compose...${NC}"
        sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        sudo chmod +x /usr/local/bin/docker-compose
    fi
    
    # 配置防火墙
    echo -e "${YELLOW}🔥 配置防火墙...${NC}"
    sudo ufw --force enable
    sudo ufw allow ssh
    sudo ufw allow 80/tcp
    sudo ufw allow 443/tcp
    
    # 创建项目目录
    mkdir -p $PROJECT_DIR
    cd $PROJECT_DIR
    
    # 创建必要目录
    mkdir -p uploads outputs logs
    
    echo -e "${GREEN}✅ 环境初始化完成！${NC}"
    echo -e "${YELLOW}💡 接下来请：${NC}"
    echo "1. 上传项目文件到 $PROJECT_DIR"
    echo "2. 配置 .env 文件"
    echo "3. 运行: $0 start"
}

start_service() {
    echo -e "${YELLOW}🚀 启动Running Hub工作流服务...${NC}"
    
    cd $PROJECT_DIR
    
    # 检查必要文件
    if [ ! -f ".env" ]; then
        echo -e "${RED}❌ 未找到.env文件，请先配置环境变量${NC}"
        exit 1
    fi
    
    if [ ! -f "docker-compose-cloud.yml" ]; then
        echo -e "${RED}❌ 未找到docker-compose-cloud.yml文件${NC}"
        exit 1
    fi
    
    # 启动服务
    docker-compose -f docker-compose-cloud.yml up -d
    
    # 等待服务启动
    echo -e "${YELLOW}⏳ 等待服务启动...${NC}"
    sleep 15
    
    # 检查服务状态
    if curl -f http://localhost/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 服务启动成功！${NC}"
        echo -e "${BLUE}🌐 访问地址: http://$(curl -s http://checkip.amazonaws.com/)${NC}"
    else
        echo -e "${RED}❌ 服务启动失败，请检查日志${NC}"
        docker-compose -f docker-compose-cloud.yml logs
    fi
}

stop_service() {
    echo -e "${YELLOW}🛑 停止服务...${NC}"
    cd $PROJECT_DIR
    docker-compose -f docker-compose-cloud.yml down
    echo -e "${GREEN}✅ 服务已停止${NC}"
}

restart_service() {
    echo -e "${YELLOW}🔄 重启服务...${NC}"
    stop_service
    sleep 3
    start_service
}

show_status() {
    echo -e "${BLUE}📊 服务状态:${NC}"
    cd $PROJECT_DIR
    docker-compose -f docker-compose-cloud.yml ps
    
    echo -e "\n${BLUE}💾 磁盘使用:${NC}"
    df -h
    
    echo -e "\n${BLUE}🧠 内存使用:${NC}"
    free -h
    
    echo -e "\n${BLUE}⚡ CPU使用:${NC}"
    top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print "CPU使用率: " 100 - $1 "%"}'
}

show_logs() {
    echo -e "${BLUE}📋 服务日志:${NC}"
    cd $PROJECT_DIR
    
    if [ "$2" = "follow" ] || [ "$2" = "-f" ]; then
        docker-compose -f docker-compose-cloud.yml logs -f
    else
        docker-compose -f docker-compose-cloud.yml logs --tail=50
    fi
}

update_service() {
    echo -e "${YELLOW}🔄 更新服务...${NC}"
    cd $PROJECT_DIR
    
    # 备份当前配置
    backup_data
    
    # 重新构建镜像
    docker-compose -f docker-compose-cloud.yml build --no-cache
    
    # 重启服务
    restart_service
    
    echo -e "${GREEN}✅ 服务更新完成${NC}"
}

setup_ssl() {
    echo -e "${YELLOW}🔒 配置SSL证书...${NC}"
    
    # 检查域名配置
    source $PROJECT_DIR/.env
    if [ "$DOMAIN" = "your-domain.com" ] || [ -z "$DOMAIN" ]; then
        echo -e "${RED}❌ 请先在.env文件中配置DOMAIN和EMAIL${NC}"
        exit 1
    fi
    
    # 停止nginx容器
    cd $PROJECT_DIR
    docker-compose -f docker-compose-cloud.yml stop nginx
    
    # 获取SSL证书
    sudo certbot certonly --standalone -d $DOMAIN --email $EMAIL --agree-tos --non-interactive
    
    # 更新nginx配置中的域名
    sed -i "s/your-domain/$DOMAIN/g" nginx-cloud.conf
    
    # 重启服务
    docker-compose -f docker-compose-cloud.yml up -d
    
    echo -e "${GREEN}✅ SSL证书配置完成${NC}"
    echo -e "${BLUE}🌐 HTTPS访问地址: https://$DOMAIN${NC}"
}

backup_data() {
    echo -e "${YELLOW}💾 备份数据...${NC}"
    
    BACKUP_DIR="/home/$USER/backups"
    BACKUP_FILE="running-hub-backup-$(date +%Y%m%d_%H%M%S).tar.gz"
    
    mkdir -p $BACKUP_DIR
    
    cd $PROJECT_DIR
    tar -czf "$BACKUP_DIR/$BACKUP_FILE" \
        --exclude='logs' \
        --exclude='node_modules' \
        --exclude='.git' \
        .
    
    echo -e "${GREEN}✅ 备份完成: $BACKUP_DIR/$BACKUP_FILE${NC}"
    
    # 保留最近7天的备份
    find $BACKUP_DIR -name "running-hub-backup-*.tar.gz" -mtime +7 -delete
}

clean_files() {
    echo -e "${YELLOW}🧹 清理临时文件...${NC}"
    
    cd $PROJECT_DIR
    
    # 清理上传的临时文件（保留最近24小时）
    find uploads -name "*.jpg" -o -name "*.png" -o -name "*.jpeg" -o -name "*.webp" | \
    while read file; do
        if [ $(find "$file" -mtime +1 | wc -l) -gt 0 ]; then
            rm -f "$file"
        fi
    done
    
    # 清理输出文件（保留最近7天）
    find outputs -type f -mtime +7 -delete
    
    # 清理Docker
    docker system prune -f
    
    echo -e "${GREEN}✅ 清理完成${NC}"
}

monitor_service() {
    echo -e "${BLUE}📊 开始监控服务状态...${NC}"
    echo "按 Ctrl+C 停止监控"
    
    while true; do
        clear
        echo -e "${BLUE}=== Running Hub 工作流服务监控 ===${NC}"
        echo "时间: $(date)"
        echo ""
        
        # 服务状态
        echo -e "${YELLOW}🔧 容器状态:${NC}"
        cd $PROJECT_DIR
        docker-compose -f docker-compose-cloud.yml ps
        
        echo ""
        
        # 健康检查
        if curl -f http://localhost/health > /dev/null 2>&1; then
            echo -e "${GREEN}✅ 服务健康状态: 正常${NC}"
        else
            echo -e "${RED}❌ 服务健康状态: 异常${NC}"
        fi
        
        echo ""
        
        # 系统资源
        echo -e "${YELLOW}💻 系统资源:${NC}"
        echo "CPU: $(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1 "%"}')"
        echo "内存: $(free | grep Mem | awk '{printf "%.1f%%", $3/$2 * 100.0}')"
        echo "磁盘: $(df -h / | awk 'NR==2{print $5}')"
        
        echo ""
        
        # 最近的日志
        echo -e "${YELLOW}📋 最近日志:${NC}"
        docker-compose -f docker-compose-cloud.yml logs --tail=3 running-hub-workflow-api 2>/dev/null | tail -3
        
        sleep 10
    done
}

# 主程序
case "$1" in
    setup)
        setup_environment
        ;;
    start)
        start_service
        ;;
    stop)
        stop_service
        ;;
    restart)
        restart_service
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "$@"
        ;;
    update)
        update_service
        ;;
    ssl)
        setup_ssl
        ;;
    backup)
        backup_data
        ;;
    clean)
        clean_files
        ;;
    monitor)
        monitor_service
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo -e "${RED}❌ 未知命令: $1${NC}"
        echo ""
        show_help
        exit 1
        ;;
esac 