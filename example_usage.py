#!/usr/bin/env python3
"""
Running Hub API 使用示例
演示如何使用Running Hub进行AI生图
"""

from running_hub_client import RunningHubClient
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def main():
    # 初始化客户端
    # 请在.env文件中设置你的API密钥
    api_key = os.getenv("RUNNING_HUB_API_KEY")
    if not api_key:
        print("请设置RUNNING_HUB_API_KEY环境变量")
        return
    
    client = RunningHubClient(api_key=api_key)
    
    # 示例1: 简单文本生图
    print("=== 示例1: 简单文本生图 ===")
    try:
        prompt = "a beautiful sunset over mountains, photorealistic, 8k"
        images = client.generate_image(
            prompt=prompt,
            model="flux-dev",
            width=1024,
            height=1024,
            steps=20
        )
        print(f"生成成功! 图片保存在: {images}")
    except Exception as e:
        print(f"生成失败: {e}")
    
    # 示例2: 高级参数设置
    print("\n=== 示例2: 高级参数设置 ===")
    try:
        prompt = "a cute cat wearing a wizard hat, digital art, highly detailed"
        negative_prompt = "blurry, low quality, distorted"
        
        images = client.generate_image(
            prompt=prompt,
            negative_prompt=negative_prompt,
            model="flux-dev",
            width=768,
            height=768,
            steps=30,
            cfg_scale=8.0,
            seed=12345,
            output_dir="cat_images"
        )
        print(f"生成成功! 图片保存在: {images}")
    except Exception as e:
        print(f"生成失败: {e}")
    
    # 示例3: 分步操作（创建任务 -> 监控 -> 下载）
    print("\n=== 示例3: 分步操作 ===")
    try:
        prompt = "a futuristic city with flying cars, cyberpunk style"
        
        # 创建任务
        job_response = client.create_text_to_image_job(
            prompt=prompt,
            model="flux-dev",
            width=1024,
            height=1024
        )
        job_id = job_response.get("job_id") or job_response.get("id")
        print(f"任务创建成功，ID: {job_id}")
        
        # 等待完成
        result = client.wait_for_completion(job_id)
        print("任务完成!")
        
        # 下载图片
        images = client.download_images(result, "cyberpunk_images")
        print(f"图片下载完成: {images}")
        
    except Exception as e:
        print(f"操作失败: {e}")
    
    # 示例4: 获取可用模型
    print("\n=== 示例4: 获取可用模型 ===")
    try:
        models = client.list_available_models()
        print("可用模型:")
        for model in models:
            print(f"- {model.get('name', 'Unknown')}: {model.get('description', 'No description')}")
    except Exception as e:
        print(f"获取模型列表失败: {e}")

if __name__ == "__main__":
    main() 