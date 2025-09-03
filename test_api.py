#!/usr/bin/env python3
"""
Running Hub API 测试脚本
用于测试API的各种功能
"""

import requests
import json
import time
import os
from typing import Dict, Any

class APITester:
    def __init__(self, base_url: str = "http://localhost"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
    
    def test_health_check(self) -> bool:
        """测试健康检查接口"""
        print("🔍 测试健康检查接口...")
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 健康检查通过: {data.get('status')}")
                return True
            else:
                print(f"❌ 健康检查失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 健康检查异常: {e}")
            return False
    
    def test_get_models(self) -> bool:
        """测试获取模型列表"""
        print("🔍 测试获取模型列表...")
        try:
            response = self.session.get(f"{self.base_url}/api/models")
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    models = data.get('models', [])
                    print(f"✅ 获取到{len(models)}个模型")
                    for model in models[:3]:  # 只显示前3个
                        print(f"   - {model.get('name', 'Unknown')}")
                    return True
                else:
                    print(f"❌ 获取模型失败: {data.get('error')}")
                    return False
            else:
                print(f"❌ 获取模型失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 获取模型异常: {e}")
            return False
    
    def test_sync_generate(self) -> bool:
        """测试同步生图"""
        print("🔍 测试同步生图...")
        try:
            payload = {
                "prompt": "a cute cat sitting on a windowsill, digital art",
                "model": "flux-dev",
                "width": 512,
                "height": 512,
                "steps": 10  # 使用较少步数加快测试
            }
            
            print("   发送生图请求...")
            response = self.session.post(
                f"{self.base_url}/api/generate-sync",
                json=payload,
                timeout=300  # 5分钟超时
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    job_id = data.get('job_id')
                    images = data.get('images', [])
                    print(f"✅ 同步生图成功!")
                    print(f"   任务ID: {job_id}")
                    print(f"   生成图片: {len(images)}张")
                    
                    # 测试下载图片
                    if images:
                        download_url = data.get('download_urls', [])[0]
                        print(f"   下载地址: {self.base_url}{download_url}")
                        
                        # 尝试下载第一张图片
                        download_response = self.session.get(f"{self.base_url}{download_url}")
                        if download_response.status_code == 200:
                            print("✅ 图片下载成功")
                        else:
                            print(f"⚠️  图片下载失败: {download_response.status_code}")
                    
                    return True
                else:
                    print(f"❌ 同步生图失败: {data.get('error')}")
                    return False
            else:
                print(f"❌ 同步生图失败: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            print("❌ 同步生图超时")
            return False
        except Exception as e:
            print(f"❌ 同步生图异常: {e}")
            return False
    
    def test_async_generate(self) -> bool:
        """测试异步生图"""
        print("🔍 测试异步生图...")
        try:
            # 1. 创建任务
            payload = {
                "prompt": "a beautiful landscape with mountains and lake",
                "model": "flux-dev",
                "width": 512,
                "height": 512,
                "steps": 10
            }
            
            print("   创建异步任务...")
            response = self.session.post(f"{self.base_url}/api/generate", json=payload)
            
            if response.status_code != 200:
                print(f"❌ 创建任务失败: {response.status_code}")
                return False
            
            data = response.json()
            if not data.get('success'):
                print(f"❌ 创建任务失败: {data.get('error')}")
                return False
            
            job_id = data.get('job_id')
            print(f"✅ 任务创建成功: {job_id}")
            
            # 2. 轮询任务状态
            print("   等待任务完成...")
            max_attempts = 60  # 最多等待5分钟
            attempt = 0
            
            while attempt < max_attempts:
                status_response = self.session.get(f"{self.base_url}/api/status/{job_id}")
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    status = status_data.get('status', 'unknown')
                    
                    print(f"   状态: {status}")
                    
                    if status == 'completed':
                        print("✅ 任务完成!")
                        
                        # 3. 获取结果
                        result_response = self.session.get(f"{self.base_url}/api/result/{job_id}")
                        if result_response.status_code == 200:
                            result_data = result_response.json()
                            if result_data.get('success'):
                                images = result_data.get('images', [])
                                print(f"✅ 获取结果成功: {len(images)}张图片")
                                return True
                            else:
                                print(f"❌ 获取结果失败: {result_data.get('error')}")
                                return False
                        else:
                            print(f"❌ 获取结果失败: {result_response.status_code}")
                            return False
                    
                    elif status == 'failed':
                        print("❌ 任务失败")
                        return False
                    
                    # 继续等待
                    time.sleep(5)
                    attempt += 1
                else:
                    print(f"❌ 获取状态失败: {status_response.status_code}")
                    return False
            
            print("❌ 任务超时")
            return False
            
        except Exception as e:
            print(f"❌ 异步生图异常: {e}")
            return False
    
    def test_job_list(self) -> bool:
        """测试任务列表"""
        print("🔍 测试任务列表...")
        try:
            response = self.session.get(f"{self.base_url}/api/jobs")
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    jobs = data.get('jobs', [])
                    total = data.get('total', 0)
                    print(f"✅ 获取任务列表成功: 共{total}个任务")
                    
                    # 显示最近的几个任务
                    for job in jobs[:3]:
                        job_id = job.get('job_id', 'Unknown')
                        status = job.get('status', 'Unknown')
                        prompt = job.get('prompt', 'No prompt')[:50]
                        print(f"   - {job_id[:8]}... | {status} | {prompt}...")
                    
                    return True
                else:
                    print(f"❌ 获取任务列表失败: {data.get('error')}")
                    return False
            else:
                print(f"❌ 获取任务列表失败: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 获取任务列表异常: {e}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """运行所有测试"""
        print("🚀 开始运行API测试套件...\n")
        
        results = {}
        
        # 基础测试
        results['health_check'] = self.test_health_check()
        print()
        
        results['get_models'] = self.test_get_models()
        print()
        
        # 如果基础测试通过，继续功能测试
        if results['health_check']:
            results['sync_generate'] = self.test_sync_generate()
            print()
            
            results['async_generate'] = self.test_async_generate()
            print()
            
            results['job_list'] = self.test_job_list()
            print()
        else:
            print("⚠️  基础测试失败，跳过功能测试")
            results.update({
                'sync_generate': False,
                'async_generate': False,
                'job_list': False
            })
        
        # 输出测试结果
        print("=" * 50)
        print("📊 测试结果汇总:")
        print("=" * 50)
        
        passed = 0
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
            if result:
                passed += 1
        
        print(f"\n总计: {passed}/{total} 个测试通过")
        
        if passed == total:
            print("🎉 所有测试通过! API服务运行正常")
        else:
            print("⚠️  部分测试失败，请检查服务状态")
        
        return results

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Running Hub API 测试工具')
    parser.add_argument('--url', default='http://localhost', help='API服务地址')
    parser.add_argument('--test', choices=['health', 'models', 'sync', 'async', 'jobs', 'all'], 
                       default='all', help='要运行的测试')
    
    args = parser.parse_args()
    
    tester = APITester(args.url)
    
    if args.test == 'all':
        tester.run_all_tests()
    elif args.test == 'health':
        tester.test_health_check()
    elif args.test == 'models':
        tester.test_get_models()
    elif args.test == 'sync':
        tester.test_sync_generate()
    elif args.test == 'async':
        tester.test_async_generate()
    elif args.test == 'jobs':
        tester.test_job_list()

if __name__ == '__main__':
    main() 