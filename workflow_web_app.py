#!/usr/bin/env python3
"""
Running Hub 工作流 Web API 服务
提供基于用户自定义工作流的AI处理服务
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import threading
from datetime import datetime
from typing import Dict, Any
import logging
from running_hub_workflow_client import RunningHubWorkflowClient
from dotenv import load_dotenv
from werkzeug.utils import secure_filename

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)  # 允许跨域请求

# 配置文件上传
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 全局变量
workflow_client = None
job_status_cache = {}

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_client():
    """初始化Running Hub工作流客户端"""
    global workflow_client
    api_key = os.getenv("RUNNING_HUB_API_KEY")
    if not api_key:
        logger.error("未设置RUNNING_HUB_API_KEY环境变量")
        return False
    
    try:
        workflow_client = RunningHubWorkflowClient(api_key=api_key)
        logger.info("Running Hub工作流客户端初始化成功")
        return True
    except Exception as e:
        logger.error(f"Running Hub工作流客户端初始化失败: {e}")
        return False

@app.route('/')
def index():
    """主页"""
    return app.send_static_file('workflow_index.html')

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Running Hub Workflow API Service"
    })

@app.route('/api/workflows', methods=['GET'])
def get_workflows():
    """获取可用工作流列表"""
    try:
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        workflows = workflow_client.list_available_workflows()
        return jsonify({
            "success": True,
            "workflows": workflows
        })
    except Exception as e:
        logger.error(f"获取工作流列表失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/workflows/<workflow_id>', methods=['GET'])
def get_workflow_info(workflow_id):
    """获取工作流详细信息"""
    try:
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        workflow_info = workflow_client.get_workflow_info(workflow_id)
        return jsonify({
            "success": True,
            "workflow": workflow_info
        })
    except Exception as e:
        logger.error(f"获取工作流信息失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """文件上传接口"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "没有文件"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "没有选择文件"}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # 添加时间戳避免文件名冲突
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{filename}"
            
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            return jsonify({
                "success": True,
                "filename": filename,
                "filepath": filepath
            })
        else:
            return jsonify({"error": "不支持的文件类型"}), 400
            
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/workflow/character-action', methods=['POST'])
def run_character_action_workflow():
    """运行人物动作变换工作流"""
    try:
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        # 验证必需参数
        image_filename = data.get('image_filename')
        action_prompt = data.get('action_prompt')
        
        if not image_filename or not action_prompt:
            return jsonify({"error": "缺少必需参数: image_filename, action_prompt"}), 400
        
        # 构建图片路径
        image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
        if not os.path.exists(image_path):
            return jsonify({"error": "图片文件不存在"}), 404
        
        # 获取可选参数
        seed = data.get('seed')
        sync = data.get('sync', False)  # 是否同步执行
        
        if sync:
            # 同步执行
            job_id = str(uuid.uuid4())
            output_dir = f"outputs/{job_id}"
            
            image_paths = workflow_client.run_character_action_workflow(
                image_path=image_path,
                action_prompt=action_prompt,
                output_dir=output_dir,
                seed=seed
            )
            
            return jsonify({
                "success": True,
                "job_id": job_id,
                "status": "completed",
                "images": [os.path.basename(path) for path in image_paths],
                "download_urls": [f"/api/download/{job_id}/{os.path.basename(path)}" for path in image_paths],
                "message": f"成功生成{len(image_paths)}张图片"
            })
        else:
            # 异步执行
            job_response = workflow_client.create_character_action_job(
                image_path=image_path,
                action_prompt=action_prompt,
                seed=seed
            )
            
            job_id = job_response.get("job_id") or job_response.get("id")
            
            # 缓存任务信息
            job_status_cache[job_id] = {
                "workflow_type": "character_action",
                "status": "created",
                "created_at": datetime.now().isoformat(),
                "image_filename": image_filename,
                "action_prompt": action_prompt,
                "seed": seed
            }
            
            return jsonify({
                "success": True,
                "job_id": job_id,
                "status": "created",
                "message": "人物动作变换任务创建成功"
            })
            
    except Exception as e:
        logger.error(f"人物动作变换失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/workflow/dual-image-consistency', methods=['POST'])
def run_dual_image_consistency_workflow():
    """运行双图人物一致性工作流"""
    try:
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400
        
        # 验证必需参数
        image1_filename = data.get('image1_filename')
        image2_filename = data.get('image2_filename')
        consistency_prompt = data.get('consistency_prompt')
        
        if not all([image1_filename, image2_filename, consistency_prompt]):
            return jsonify({"error": "缺少必需参数: image1_filename, image2_filename, consistency_prompt"}), 400
        
        # 构建图片路径
        image1_path = os.path.join(app.config['UPLOAD_FOLDER'], image1_filename)
        image2_path = os.path.join(app.config['UPLOAD_FOLDER'], image2_filename)
        
        if not os.path.exists(image1_path):
            return jsonify({"error": "图片1文件不存在"}), 404
        if not os.path.exists(image2_path):
            return jsonify({"error": "图片2文件不存在"}), 404
        
        # 获取可选参数
        seed = data.get('seed')
        sync = data.get('sync', False)
        
        if sync:
            # 同步执行
            job_id = str(uuid.uuid4())
            output_dir = f"outputs/{job_id}"
            
            image_paths = workflow_client.run_dual_image_consistency_workflow(
                image1_path=image1_path,
                image2_path=image2_path,
                consistency_prompt=consistency_prompt,
                output_dir=output_dir,
                seed=seed
            )
            
            return jsonify({
                "success": True,
                "job_id": job_id,
                "status": "completed",
                "images": [os.path.basename(path) for path in image_paths],
                "download_urls": [f"/api/download/{job_id}/{os.path.basename(path)}" for path in image_paths],
                "message": f"成功生成{len(image_paths)}张图片"
            })
        else:
            # 异步执行
            job_response = workflow_client.create_dual_image_consistency_job(
                image1_path=image1_path,
                image2_path=image2_path,
                consistency_prompt=consistency_prompt,
                seed=seed
            )
            
            job_id = job_response.get("job_id") or job_response.get("id")
            
            # 缓存任务信息
            job_status_cache[job_id] = {
                "workflow_type": "dual_image_consistency",
                "status": "created",
                "created_at": datetime.now().isoformat(),
                "image1_filename": image1_filename,
                "image2_filename": image2_filename,
                "consistency_prompt": consistency_prompt,
                "seed": seed
            }
            
            return jsonify({
                "success": True,
                "job_id": job_id,
                "status": "created",
                "message": "双图人物一致性任务创建成功"
            })
            
    except Exception as e:
        logger.error(f"双图人物一致性处理失败: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/status/<job_id>', methods=['GET'])
def get_job_status(job_id):
    """获取任务状态"""
    try:
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        # 从Running Hub获取最新状态
        status = workflow_client.get_job_status(job_id)
        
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
        if not workflow_client:
            return jsonify({"error": "服务未初始化"}), 500
        
        # 获取任务状态
        status = workflow_client.get_job_status(job_id)
        
        if status.get("status") != "completed":
            return jsonify({
                "success": False,
                "error": f"任务未完成，当前状态: {status.get('status', 'unknown')}"
            }), 400
        
        # 下载图片
        output_dir = f"outputs/{job_id}"
        image_paths = workflow_client.download_images(status, output_dir)
        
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
    
    # 创建必要目录
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)
    
    # 启动服务
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"启动Running Hub工作流API服务，端口: {port}")
    app.run(host='0.0.0.0', port=port, debug=debug) 