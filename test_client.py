#!/usr/bin/env python3
"""
测试Running Hub客户端
"""

import os
import traceback
from dotenv import load_dotenv
from running_hub_client import RunningHubClient

# 加载环境变量
load_dotenv()

def test_client():
    """测试客户端初始化和基本功能"""
    try:
        api_key = os.getenv("RUNNING_HUB_API_KEY")
        
        if not api_key:
            print("❌ 未找到API密钥")
            return False
            
        print(f"API密钥: {api_key[:10]}...")
        
        # 初始化客户端
        client = RunningHubClient(api_key=api_key)
        print("✅ 客户端初始化成功")
        
        # 测试获取模型列表
        models = client.list_available_models()
        print(f"✅ 可用模型: {len(models)}个")
        for model in models:
            print(f"  - {model['name']}: {model['description']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 客户端测试失败: {e}")
        print("详细错误信息:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 测试Running Hub客户端...")
    success = test_client()
    if success:
        print("🎉 客户端测试通过！")
    else:
        print("💥 客户端测试失败！") 