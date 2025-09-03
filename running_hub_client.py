#!/usr/bin/env python3
"""
Running Hub API客户端
提供与Running Hub平台的API交互功能
"""

import requests
import time
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class RunningHubClient:
    """Running Hub API客户端"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.runninghub.ai"):
        """
        初始化客户端
        
        Args:
            api_key: Running Hub API密钥
            base_url: API基础URL
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'RunningHub-Python-Client/1.0'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        发送HTTP请求
        
        Args:
            method: HTTP方法
            endpoint: API端点
            **kwargs: 请求参数
            
        Returns:
            响应数据
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API请求失败: {e}")
            raise Exception(f"API请求失败: {str(e)}")
        except json.JSONDecodeError as e:
            logger.error(f"响应解析失败: {e}")
            raise Exception(f"响应解析失败: {str(e)}")
    
    def list_available_models(self) -> List[Dict[str, str]]:
        """
        获取可用模型列表
        
        Returns:
            模型列表
        """
        try:
            # 返回默认支持的模型列表
            return [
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
        except Exception as e:
            logger.error(f"获取模型列表失败: {e}")
            return []
    
    def create_generation_task(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        创建图片生成任务
        
        Args:
            prompt: 提示词
            **kwargs: 其他参数
            
        Returns:
            任务信息
        """
        data = {
            "prompt": prompt,
            "model": kwargs.get("model", "flux-dev"),
            "width": kwargs.get("width", 1024),
            "height": kwargs.get("height", 1024),
            "steps": kwargs.get("steps", 20),
            "cfg_scale": kwargs.get("cfg_scale", 7.5),
            "negative_prompt": kwargs.get("negative_prompt", ""),
        }
        
        if "seed" in kwargs:
            data["seed"] = kwargs["seed"]
        
        try:
            response = self._make_request("POST", "/v1/generate", json=data)
            return response
        except Exception as e:
            logger.error(f"创建生成任务失败: {e}")
            raise
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务状态信息
        """
        try:
            response = self._make_request("GET", f"/v1/tasks/{task_id}")
            return response
        except Exception as e:
            logger.error(f"获取任务状态失败: {e}")
            raise
    
    def wait_for_completion(self, task_id: str, timeout: int = 300, poll_interval: int = 5) -> Dict[str, Any]:
        """
        等待任务完成
        
        Args:
            task_id: 任务ID
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）
            
        Returns:
            完成的任务信息
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                status = self.get_task_status(task_id)
                
                if status.get("status") == "completed":
                    return status
                elif status.get("status") == "failed":
                    raise Exception(f"任务失败: {status.get('error', '未知错误')}")
                
                time.sleep(poll_interval)
                
            except Exception as e:
                logger.error(f"轮询任务状态失败: {e}")
                raise
        
        raise Exception(f"任务超时: {timeout}秒")
    
    def generate_sync(self, prompt: str, **kwargs) -> Dict[str, Any]:
        """
        同步生成图片
        
        Args:
            prompt: 提示词
            **kwargs: 其他参数
            
        Returns:
            生成结果
        """
        try:
            # 创建任务
            task = self.create_generation_task(prompt, **kwargs)
            task_id = task.get("task_id") or task.get("id")
            
            if not task_id:
                raise Exception("未获取到任务ID")
            
            # 等待完成
            result = self.wait_for_completion(task_id)
            return result
            
        except Exception as e:
            logger.error(f"同步生成失败: {e}")
            raise
    
    def create_workflow_task(self, workflow_type: str, **kwargs) -> Dict[str, Any]:
        """
        创建工作流任务
        
        Args:
            workflow_type: 工作流类型
            **kwargs: 工作流参数
            
        Returns:
            任务信息
        """
        data = {
            "workflow_type": workflow_type,
            **kwargs
        }
        
        try:
            response = self._make_request("POST", "/v1/workflows", json=data)
            return response
        except Exception as e:
            logger.error(f"创建工作流任务失败: {e}")
            raise
    
    def upload_image(self, image_path: str) -> str:
        """
        上传图片
        
        Args:
            image_path: 图片路径
            
        Returns:
            上传后的文件名或URL
        """
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                # 临时移除Content-Type头以支持文件上传
                headers = {k: v for k, v in self.session.headers.items() if k != 'Content-Type'}
                response = requests.post(
                    f"{self.base_url}/v1/upload",
                    files=files,
                    headers=headers
                )
                response.raise_for_status()
                result = response.json()
                return result.get("filename") or result.get("url")
        except Exception as e:
            logger.error(f"上传图片失败: {e}")
            raise Exception(f"上传图片失败: {str(e)}") 