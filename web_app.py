#!/usr/bin/env python3
"""
Running Hub Web API 服务
提供基于Running Hub的AI生图Web API
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import threading
from datetime import datetime
from typing import Dict, Any
import logging
from running_hub_client import RunningHubClient
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)  # 允许跨域请求

# 全局变量
running_hub_client = None
job_status_cache = {}  # 缓存任务状态

def init_client():
    """初始化Running Hub客户端"""
    global running_hub_client
    api_key = os.getenv("RUNNING_HUB_API_KEY")
    if not api_key:
        logger.error("未设置RUNNING_HUB_API_KEY环境变量")
        return False
    
    try:
        running_hub_client = RunningHubClient(api_key=api_key)
        logger.info("Running Hub客户端初始化成功")
        return True
    except Exception as e:
        logger.error(f"Running Hub客户端初始化失败: {e}")
        return False

@app.route('/')
def index():
    """主页"""
    return app.send_static_file('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Running Hub API Service"
    })

@app.route('/api/models', methods=['GET'])
def get_models():
    """获取可用模型列表"""
    try:
        if not running_hub_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        models = running_hub_client.list_available_models()
        return jsonify({
            "success": True,
            "models": models
        })
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/generate', methods=['POST'])
def generate_image():
    """创建图片生成任务"""
    try:
        if not running_hub_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        # 验证必需参数
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({"error": "缺少prompt参数"}), 400
        
        # 提取参数
        model = data.get('model', 'flux-dev')
        width = data.get('width', 1024)
        height = data.get('height', 1024)
        steps = data.get('steps', 20)
        cfg_scale = data.get('cfg_scale', 7.5)
        seed = data.get('seed')
        negative_prompt = data.get('negative_prompt', '')
        
        # 创建任务
        job_response = running_hub_client.create_text_to_image_job(
            prompt=prompt,
            model=model,
            width=width,
            height=height,
            steps=steps,
            cfg_scale=cfg_scale,
            seed=seed,
            negative_prompt=negative_prompt
        )
        
        job_id = job_response.get("job_id") or job_response.get("id")
        
        # 缓存任务信息
        job_status_cache[job_id] = {
            "status": "created",
            "created_at": datetime.now().isoformat(),
            "prompt": prompt,
            "model": model,
            "parameters": {
                "width": width,
                "height": height,
                "steps": steps,
                "cfg_scale": cfg_scale,
                "seed": seed,
                "negative_prompt": negative_prompt
            }
        }
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "status": "created",
            "message": "任务创建成功"
        })
        
    except Exception as e:
        logger.error(f"创建生图任务失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """获取任务状态"""
    try:
        if not running_hub_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        # 从Running Hub获取最新状态
        status = running_hub_client.get_job_status(job_id)
        
        # 更新缓存
        if job_id in job_status_cache:
            job_status_cache[job_id].update({
                "status": status.get("status", "unknown"),
                "updated_at": datetime.now().isoformat()
            })
            if status.get("status") == "completed":
                job_status_cache[job_id]["completed_at"] = datetime.now().isoformat()
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "status": status.get("status", "unknown"),
            "result": status if status.get("status") == "completed" else None
        })
        
    except Exception as e:
        logger.error(f"获取任务状态失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/result/<job_id>', methods=['GET'])
def get_job_result(job_id):
    """获取任务结果并下载图片"""
    try:
        if not running_hub_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        # 获取任务状态
        status = running_hub_client.get_job_status(job_id)
        
        if status.get("status") != "completed":
            return jsonify({
                "success": False,
                "error": f"任务未完成，当前状态: {status.get('status', 'unknown')}"
            }), 400
        
        # 下载图片
        output_dir = f"outputs/{job_id}"
        image_paths = running_hub_client.download_images(status, output_dir)
        
        if not image_paths:
            return jsonify({
                "success": False,
                "error": "未找到生成的图片"
            }), 404
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "images": [os.path.basename(path) for path in image_paths],
            "download_urls": [f"/api/download/{job_id}/{os.path.basename(path)}" for path in image_paths]
        })
        
    except Exception as e:
        logger.error(f"获取任务结果失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/download/<job_id>/<filename>', methods=['GET'])
def download_image(job_id, filename):
    """下载生成的图片"""
    try:
        file_path = os.path.join("outputs", job_id, filename)
        
        if not os.path.exists(file_path):
            return jsonify({"error": "文件不存在"}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        logger.error(f"下载图片失败: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/generate-sync', methods=['POST'])
def generate_image_sync():
    """同步生成图片（等待完成后返回结果）"""
    try:
        if not running_hub_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        prompt = data.get('prompt')
        if not prompt:
            return jsonify({"error": "缺少prompt参数"}), 400
        
        # 提取参数
        model = data.get('model', 'flux-dev')
        width = data.get('width', 1024)
        height = data.get('height', 1024)
        steps = data.get('steps', 20)
        cfg_scale = data.get('cfg_scale', 7.5)
        seed = data.get('seed')
        negative_prompt = data.get('negative_prompt', '')
        timeout = data.get('timeout', 300)  # 默认5分钟超时
        
        # 生成唯一的输出目录
        job_id = str(uuid.uuid4())
        output_dir = f"outputs/{job_id}"
        
        # 一键生成图片
        image_paths = running_hub_client.generate_image(
            prompt=prompt,
            model=model,
            width=width,
            height=height,
            steps=steps,
            cfg_scale=cfg_scale,
            seed=seed,
            negative_prompt=negative_prompt,
            output_dir=output_dir
        )
        
        return jsonify({
            "success": True,
            "job_id": job_id,
            "images": [os.path.basename(path) for path in image_paths],
            "download_urls": [f"/api/download/{job_id}/{os.path.basename(path)}" for path in image_paths],
            "message": f"成功生成{len(image_paths)}张图片"
        })
        
    except Exception as e:
        logger.error(f"同步生成图片失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/jobs', methods=['GET'])
def list_jobs():
    """获取任务列表"""
    try:
        jobs = []
        for job_id, job_info in job_status_cache.items():
            jobs.append({
                "job_id": job_id,
                **job_info
            })
        
        # 按创建时间排序
        jobs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return jsonify({
            "success": True,
            "jobs": jobs,
            "total": len(jobs)
        })
        
    except Exception as e:
        logger.error(f"获取任务列表失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "接口不存在"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "服务器内部错误"}), 500

if __name__ == '__main__':
    # 初始化客户端
    if not init_client():
        logger.error("无法启动服务：客户端初始化失败")
        exit(1)
    
    # 创建输出目录
    os.makedirs("outputs", exist_ok=True)
    
    # 启动服务
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"启动Running Hub API服务，端口: {port}")
    app.run(host='0.0.0.0', port=port, debug=debug) 