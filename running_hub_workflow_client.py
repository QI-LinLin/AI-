import requests
import json
import base64
import time
import os
from typing import Dict, Any, Optional, List
from PIL import Image
import io

class RunningHubWorkflowClient:
    """
    Running Hub 工作流客户端
    专门用于调用用户自定义的ComfyUI工作流
    """
    
    def __init__(self, api_key: str, base_url: str = "https://api.runninghub.ai"):
        """
        初始化客户端
        
        Args:
            api_key: Running Hub API密钥
            base_url: API基础URL
        """
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # 加载预定义的工作流
        self.workflows = self._load_workflows()
    
    def _load_workflows(self) -> Dict[str, Dict]:
        """加载预定义的工作流"""
        workflows = {}
        
        # 工作流1: 人物一致性动作变换
        workflows["character_action_transform"] = {
            "name": "人物一致性动作变换",
            "description": "保持人物一致性的情况下变换动作姿态",
            "file": "Nano_Banana，人物一致性变换动作.json",
            "inputs": {
                "image": {"type": "IMAGE", "required": True, "description": "输入人物图片"},
                "prompt": {"type": "STRING", "required": True, "description": "动作变换描述"}
            }
        }
        
        # 工作流2: 双图人物一致性
        workflows["dual_image_consistency"] = {
            "name": "双图人物一致性",
            "description": "基于两张图片进行人物一致性处理",
            "file": "Nano-banana双图人物一致性.json",
            "inputs": {
                "image1": {"type": "IMAGE", "required": True, "description": "参考图片1"},
                "image2": {"type": "IMAGE", "required": True, "description": "参考图片2"},
                "prompt": {"type": "STRING", "required": True, "description": "处理描述"}
            }
        }
        
        return workflows
    
    def load_workflow_from_file(self, workflow_file: str) -> Dict[str, Any]:
        """
        从文件加载工作流配置
        
        Args:
            workflow_file: 工作流JSON文件路径
            
        Returns:
            工作流配置字典
        """
        try:
            with open(workflow_file, 'r', encoding='utf-8') as f:
                workflow_data = json.load(f)
            return workflow_data
        except Exception as e:
            raise Exception(f"加载工作流文件失败: {e}")
    
    def create_character_action_job(self, 
                                   image_path: str,
                                   action_prompt: str,
                                   seed: Optional[int] = None) -> Dict[str, Any]:
        """
        创建人物一致性动作变换任务
        
        Args:
            image_path: 输入图片路径
            action_prompt: 动作描述提示词
            seed: 随机种子
            
        Returns:
            任务响应
        """
        # 加载工作流
        workflow = self.load_workflow_from_file("Nano_Banana，人物一致性变换动作.json")
        
        # 上传图片并获取图片ID
        image_id = self._upload_image(image_path)
        
        # 更新工作流参数
        workflow = self._update_character_action_workflow(
            workflow, image_id, action_prompt, seed
        )
        
        return self._submit_workflow_job(workflow)
    
    def create_dual_image_consistency_job(self,
                                        image1_path: str,
                                        image2_path: str,
                                        consistency_prompt: str,
                                        seed: Optional[int] = None) -> Dict[str, Any]:
        """
        创建双图人物一致性任务
        
        Args:
            image1_path: 第一张图片路径
            image2_path: 第二张图片路径
            consistency_prompt: 一致性处理描述
            seed: 随机种子
            
        Returns:
            任务响应
        """
        # 加载工作流
        workflow = self.load_workflow_from_file("Nano-banana双图人物一致性.json")
        
        # 上传图片
        image1_id = self._upload_image(image1_path)
        image2_id = self._upload_image(image2_path)
        
        # 更新工作流参数
        workflow = self._update_dual_image_workflow(
            workflow, image1_id, image2_id, consistency_prompt, seed
        )
        
        return self._submit_workflow_job(workflow)
    
    def _upload_image(self, image_path: str) -> str:
        """
        上传图片到Running Hub
        
        Args:
            image_path: 图片文件路径
            
        Returns:
            图片ID或文件名
        """
        try:
            with open(image_path, 'rb') as f:
                files = {'image': f}
                response = requests.post(
                    f"{self.base_url}/v1/upload",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    files=files
                )
            
            if response.status_code == 200:
                result = response.json()
                return result.get('filename') or result.get('id')
            else:
                raise Exception(f"图片上传失败: {response.status_code}")
                
        except Exception as e:
            # 如果上传失败，返回本地文件名作为fallback
            print(f"图片上传失败，使用本地文件名: {e}")
            return os.path.basename(image_path)
    
    def _update_character_action_workflow(self, 
                                        workflow: Dict[str, Any],
                                        image_id: str,
                                        action_prompt: str,
                                        seed: Optional[int] = None) -> Dict[str, Any]:
        """
        更新人物动作变换工作流参数
        """
        # 根据工作流结构更新参数
        nodes = workflow.get("nodes", [])
        
        for node in nodes:
            node_type = node.get("type")
            
            # 更新LoadImage节点
            if node_type == "LoadImage":
                node["widgets_values"][0] = image_id
            
            # 更新提示词节点
            elif node_type == "CR Prompt Text":
                node["widgets_values"][0] = action_prompt
            
            # 更新RH_Nano_Banana_Image2Image节点
            elif node_type == "RH_Nano_Banana_Image2Image":
                if seed is not None:
                    node["widgets_values"][1] = seed
        
        return workflow
    
    def _update_dual_image_workflow(self,
                                  workflow: Dict[str, Any],
                                  image1_id: str,
                                  image2_id: str,
                                  consistency_prompt: str,
                                  seed: Optional[int] = None) -> Dict[str, Any]:
        """
        更新双图一致性工作流参数
        """
        nodes = workflow.get("nodes", [])
        
        for node in nodes:
            node_type = node.get("type")
            node_id = node.get("id")
            
            # 更新LoadImage节点 - 图片1 (节点ID 22)
            if node_type == "LoadImage" and node_id == 22:
                node["widgets_values"][0] = image1_id
            
            # 更新LoadImage节点 - 图片2 (节点ID 23)
            elif node_type == "LoadImage" and node_id == 23:
                node["widgets_values"][0] = image2_id
            
            # 更新文本输入节点
            elif node_type == "Text Multiline":
                node["widgets_values"][0] = consistency_prompt
            
            # 更新RH_Nano_Banana_Image2Image节点
            elif node_type == "RH_Nano_Banana_Image2Image":
                if seed is not None:
                    node["widgets_values"][1] = seed
        
        return workflow
    
    def _submit_workflow_job(self, workflow: Dict[str, Any]) -> Dict[str, Any]:
        """
        提交工作流任务
        
        Args:
            workflow: 工作流配置
            
        Returns:
            任务响应
        """
        payload = {
            "workflow": workflow
        }
        
        response = requests.post(
            f"{self.base_url}/v1/workflow/run",
            headers=self.headers,
            json=payload
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"工作流提交失败: {response.status_code} - {response.text}")
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """获取任务状态"""
        response = requests.get(
            f"{self.base_url}/v1/jobs/{job_id}",
            headers=self.headers
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"获取任务状态失败: {response.status_code}")
    
    def wait_for_completion(self, job_id: str, timeout: int = 600, poll_interval: int = 10) -> Dict[str, Any]:
        """等待任务完成"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            status = self.get_job_status(job_id)
            
            if status.get("status") == "completed":
                return status
            elif status.get("status") == "failed":
                raise Exception(f"任务失败: {status.get('error', '未知错误')}")
            
            print(f"任务状态: {status.get('status', 'unknown')}")
            time.sleep(poll_interval)
        
        raise TimeoutError(f"任务在{timeout}秒内未完成")
    
    def download_images(self, job_result: Dict[str, Any], output_dir: str = "outputs") -> List[str]:
        """下载生成的图片"""
        os.makedirs(output_dir, exist_ok=True)
        downloaded_files = []
        
        images = job_result.get("output", {}).get("images", [])
        
        for i, image_data in enumerate(images):
            if isinstance(image_data, str):
                image_bytes = base64.b64decode(image_data)
            elif isinstance(image_data, dict) and "data" in image_data:
                data_url = image_data["data"]
                if data_url.startswith("data:image"):
                    _, encoded_data = data_url.split(",", 1)
                    image_bytes = base64.b64decode(encoded_data)
                else:
                    image_bytes = base64.b64decode(data_url)
            else:
                continue
            
            filename = f"workflow_result_{i+1}.png"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(image_bytes)
            
            downloaded_files.append(filepath)
            print(f"图片已保存: {filepath}")
        
        return downloaded_files
    
    def run_character_action_workflow(self,
                                    image_path: str,
                                    action_prompt: str,
                                    output_dir: str = "outputs",
                                    seed: Optional[int] = None) -> List[str]:
        """
        一键运行人物动作变换工作流
        
        Args:
            image_path: 输入图片路径
            action_prompt: 动作描述
            output_dir: 输出目录
            seed: 随机种子
            
        Returns:
            生成的图片文件路径列表
        """
        print(f"开始人物动作变换: {action_prompt}")
        
        # 创建任务
        job_response = self.create_character_action_job(image_path, action_prompt, seed)
        job_id = job_response.get("job_id") or job_response.get("id")
        
        print(f"任务已创建，ID: {job_id}")
        
        # 等待完成
        result = self.wait_for_completion(job_id)
        
        # 下载图片
        image_paths = self.download_images(result, output_dir)
        
        print(f"人物动作变换完成，共{len(image_paths)}张图片")
        return image_paths
    
    def run_dual_image_consistency_workflow(self,
                                          image1_path: str,
                                          image2_path: str,
                                          consistency_prompt: str,
                                          output_dir: str = "outputs",
                                          seed: Optional[int] = None) -> List[str]:
        """
        一键运行双图人物一致性工作流
        
        Args:
            image1_path: 第一张图片路径
            image2_path: 第二张图片路径
            consistency_prompt: 一致性处理描述
            output_dir: 输出目录
            seed: 随机种子
            
        Returns:
            生成的图片文件路径列表
        """
        print(f"开始双图人物一致性处理: {consistency_prompt}")
        
        # 创建任务
        job_response = self.create_dual_image_consistency_job(
            image1_path, image2_path, consistency_prompt, seed
        )
        job_id = job_response.get("job_id") or job_response.get("id")
        
        print(f"任务已创建，ID: {job_id}")
        
        # 等待完成
        result = self.wait_for_completion(job_id)
        
        # 下载图片
        image_paths = self.download_images(result, output_dir)
        
        print(f"双图人物一致性处理完成，共{len(image_paths)}张图片")
        return image_paths
    
    def list_available_workflows(self) -> List[Dict[str, Any]]:
        """获取可用工作流列表"""
        return [
            {
                "id": workflow_id,
                "name": workflow_info["name"],
                "description": workflow_info["description"],
                "inputs": workflow_info["inputs"]
            }
            for workflow_id, workflow_info in self.workflows.items()
        ]
    
    def get_workflow_info(self, workflow_id: str) -> Dict[str, Any]:
        """获取工作流详细信息"""
        if workflow_id not in self.workflows:
            raise ValueError(f"工作流 {workflow_id} 不存在")
        
        return self.workflows[workflow_id] 