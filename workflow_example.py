#!/usr/bin/env python3
"""
Running Hub 工作流使用示例
演示如何使用你的自定义工作流进行AI处理
"""

from running_hub_workflow_client import RunningHubWorkflowClient
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def main():
    # 初始化工作流客户端
    api_key = os.getenv("RUNNING_HUB_API_KEY")
    if not api_key:
        print("请设置RUNNING_HUB_API_KEY环境变量")
        return
    
    client = RunningHubWorkflowClient(api_key=api_key)
    
    # 示例1: 人物动作变换工作流
    print("=== 示例1: 人物动作变换工作流 ===")
    try:
        # 假设你有一张人物图片
        image_path = "test_images/person.jpg"  # 请替换为实际图片路径
        
        if os.path.exists(image_path):
            action_prompt = "让女人做比心的手势，人物一致性保持不变"
            
            print(f"开始处理: {action_prompt}")
            result_images = client.run_character_action_workflow(
                image_path=image_path,
                action_prompt=action_prompt,
                output_dir="character_action_results",
                seed=12345
            )
            
            print(f"✅ 人物动作变换完成!")
            print(f"生成的图片: {result_images}")
        else:
            print(f"⚠️  图片文件不存在: {image_path}")
            
    except Exception as e:
        print(f"❌ 人物动作变换失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 示例2: 双图人物一致性工作流
    print("=== 示例2: 双图人物一致性工作流 ===")
    try:
        # 假设你有两张图片
        image1_path = "test_images/person1.jpg"  # 请替换为实际图片路径
        image2_path = "test_images/person2.jpg"  # 请替换为实际图片路径
        
        if os.path.exists(image1_path) and os.path.exists(image2_path):
            consistency_prompt = "让图二的模特穿上图一的冲锋衣保留服饰的细节，站在T台上走秀，保持人物脸部以及发型一致性"
            
            print(f"开始处理: {consistency_prompt}")
            result_images = client.run_dual_image_consistency_workflow(
                image1_path=image1_path,
                image2_path=image2_path,
                consistency_prompt=consistency_prompt,
                output_dir="dual_consistency_results",
                seed=54321
            )
            
            print(f"✅ 双图人物一致性处理完成!")
            print(f"生成的图片: {result_images}")
        else:
            print(f"⚠️  图片文件不存在")
            
    except Exception as e:
        print(f"❌ 双图人物一致性处理失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 示例3: 异步处理
    print("=== 示例3: 异步处理 ===")
    try:
        image_path = "test_images/person.jpg"
        
        if os.path.exists(image_path):
            # 创建异步任务
            job_response = client.create_character_action_job(
                image_path=image_path,
                action_prompt="让人物手提一个包包走动，保持人物一致性以及保留服饰细节",
                seed=99999
            )
            
            job_id = job_response.get("job_id") or job_response.get("id")
            print(f"✅ 异步任务创建成功: {job_id}")
            
            # 等待完成
            print("⏳ 等待任务完成...")
            result = client.wait_for_completion(job_id)
            
            # 下载结果
            image_paths = client.download_images(result, "async_results")
            print(f"✅ 异步处理完成: {image_paths}")
            
    except Exception as e:
        print(f"❌ 异步处理失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 示例4: 查看可用工作流
    print("=== 示例4: 查看可用工作流 ===")
    try:
        workflows = client.list_available_workflows()
        print("可用的工作流:")
        for workflow in workflows:
            print(f"- {workflow['name']}: {workflow['description']}")
            print(f"  输入参数: {list(workflow['inputs'].keys())}")
            
    except Exception as e:
        print(f"❌ 获取工作流列表失败: {e}")

def create_test_images():
    """创建测试用的示例图片目录结构"""
    test_dir = "test_images"
    os.makedirs(test_dir, exist_ok=True)
    
    print(f"📁 请将测试图片放入 {test_dir} 目录:")
    print("  - person.jpg (用于人物动作变换)")
    print("  - person1.jpg (用于双图一致性 - 图片1)")
    print("  - person2.jpg (用于双图一致性 - 图片2)")

if __name__ == "__main__":
    # 创建测试目录
    create_test_images()
    
    # 运行示例
    main() 