#!/usr/bin/env python3
"""
简化版Running Hub Web应用
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import uuid
from datetime import datetime
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

@app.route('/')
def index():
    """主页"""
    return send_from_directory('static', 'index.html')

@app.route('/workflow_index.html')
def workflow_index():
    """工作流页面"""
    return send_from_directory('static', 'workflow_index.html')

@app.route('/mobile_workflow.html')
def mobile_workflow():
    """移动端工作流页面"""
    return send_from_directory('static', 'mobile_workflow.html')

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Running Hub API Service (Simple Version)"
    })

@app.route('/api/models', methods=['GET'])
def get_models():
    """获取可用模型列表"""
    models = [
        {
            "name": "flux-dev",
            "description": "Flux Dev model for high-quality image generation"
        },
        {
            "name": "flux-schnell", 
            "description": "Flux Schnell model for fast image generation"
        },
        {
            "name": "sdxl",
            "description": "Stable Diffusion XL model"
        }
    ]
    return jsonify({
        "success": True,
        "models": models
    })

@app.route('/api/generate-sync', methods=['POST'])
def generate_sync():
    """同步生成图片（演示版本）"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({"error": "缺少prompt参数"}), 400
        
        # 演示响应
        job_id = str(uuid.uuid4())
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "message": "演示模式：图片生成功能需要配置完整的Running Hub API",
            "status": "demo",
            "prompt": prompt
        })
        
    except Exception as e:
        logger.error(f"生成图片失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/generate', methods=['POST'])
def generate_async():
    """异步生成图片（演示版本）"""
    return generate_sync()

@app.route('/api/status/<job_id>', methods=['GET'])
def get_status(job_id):
    """获取任务状态"""
    return jsonify({
        "success": True,
        "job_id": job_id,
        "status": "demo",
        "message": "演示模式"
    })

if __name__ == '__main__':
    # 创建输出目录
    os.makedirs("outputs", exist_ok=True)
    
    # 启动服务
    port = int(os.getenv('PORT', 5000))
    
    logger.info(f"启动简化版Running Hub API服务，端口: {port}")
    app.run(host='0.0.0.0', port=port, debug=True) 