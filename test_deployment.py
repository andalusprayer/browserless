#!/usr/bin/env python3
"""
部署前测试脚本
验证所有组件是否正常工作
"""

import os
import asyncio
import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.append(str(Path(__file__).parent))

async def test_environment():
    """测试环境配置"""
    print("🔧 测试环境配置...")
    
    # 检查环境变量
    token = os.getenv("BROWSERLESS_TOKEN")
    if not token:
        print("❌ BROWSERLESS_TOKEN 环境变量未设置")
        return False
    
    print(f"✅ BROWSERLESS_TOKEN 已设置: {token[:10]}...")
    return True

async def test_browserless_connection():
    """测试Browserless.io连接"""
    print("\n🌐 测试Browserless.io连接...")
    
    try:
        from main_app import BrowserlessApplication
        
        app = BrowserlessApplication()
        
        if await app.initialize():
            print("✅ Browserless.io连接成功")
            
            # 测试基本操作
            result = await app.get_browser_info()
            if result["status"] == "success":
                print("✅ 浏览器功能正常")
                browser_info = result["browser_info"]
                print(f"   User Agent: {browser_info['user_agent'][:50]}...")
            else:
                print(f"❌ 浏览器功能测试失败: {result}")
                return False
            
            await app.close()
            return True
        else:
            print("❌ Browserless.io连接失败")
            return False
            
    except Exception as e:
        print(f"❌ 连接测试异常: {e}")
        return False

async def test_web_app_import():
    """测试Web应用导入"""
    print("\n🚀 测试Web应用导入...")
    
    try:
        import web_app
        print("✅ Web应用模块导入成功")
        return True
    except Exception as e:
        print(f"❌ Web应用导入失败: {e}")
        return False

async def test_dependencies():
    """测试依赖包"""
    print("\n📦 测试依赖包...")
    
    required_packages = [
        "playwright",
        "fastapi", 
        "uvicorn",
        "aiohttp",
        "requests",
        "pydantic"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - 未安装")
    
    if missing_packages:
        print(f"\n请安装缺失的包: pip install {' '.join(missing_packages)}")
        return False
    
    return True

async def test_file_structure():
    """测试文件结构"""
    print("\n📁 测试文件结构...")
    
    required_files = [
        "main_app.py",
        "web_app.py", 
        "requirements.txt",
        "Dockerfile",
        ".env.template"
    ]
    
    missing_files = []
    
    for file in required_files:
        if Path(file).exists():
            print(f"✅ {file}")
        else:
            missing_files.append(file)
            print(f"❌ {file} - 缺失")
    
    if missing_files:
        print(f"\n缺失的文件: {', '.join(missing_files)}")
        return False
    
    return True

async def run_demo_task():
    """运行演示任务"""
    print("\n🎯 运行演示任务...")
    
    try:
        from main_app import BrowserlessApplication
        
        app = BrowserlessApplication()
        
        if not await app.initialize():
            print("❌ 无法初始化应用")
            return False
        
        # 测试简单任务
        task = {
            "url": "https://httpbin.org/get",
            "selectors": {"title": "title"},
            "wait_time": 3
        }
        
        result = await app.run_task(task)
        
        if result["status"] == "success":
            print("✅ 演示任务执行成功")
            if "content" in result:
                content = result["content"]
                print(f"   页面标题: {content.get('title', 'N/A')}")
            return True
        else:
            print(f"❌ 演示任务失败: {result}")
            return False
            
    except Exception as e:
        print(f"❌ 演示任务异常: {e}")
        return False
    finally:
        await app.close()

async def main():
    """主测试函数"""
    print("🧪 开始部署前测试...\n")
    
    tests = [
        ("环境配置", test_environment),
        ("文件结构", test_file_structure),
        ("依赖包", test_dependencies),
        ("Browserless连接", test_browserless_connection),
        ("Web应用导入", test_web_app_import),
        ("演示任务", run_demo_task)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"测试: {test_name}")
        print(f"{'='*50}")
        
        try:
            result = await test_func()
            if result:
                passed += 1
                print(f"✅ {test_name} - 通过")
            else:
                print(f"❌ {test_name} - 失败")
        except Exception as e:
            print(f"❌ {test_name} - 异常: {e}")
    
    print(f"\n{'='*50}")
    print(f"测试结果: {passed}/{total} 通过")
    print(f"{'='*50}")
    
    if passed == total:
        print("🎉 所有测试通过！项目已准备好部署。")
        print("\n接下来的步骤:")
        print("1. 选择部署平台 (Railway/Render/AWS)")
        print("2. 设置环境变量 BROWSERLESS_TOKEN")
        print("3. 部署项目")
        print("4. 测试API端点")
        return True
    else:
        print("⚠️  有测试失败，请检查并修复问题后再部署。")
        return False

if __name__ == "__main__":
    # 检查环境变量
    if not os.getenv("BROWSERLESS_TOKEN"):
        print("⚠️  提示: 请设置BROWSERLESS_TOKEN环境变量")
        print("例如: export BROWSERLESS_TOKEN='你的API Token'")
        print()
    
    # 运行测试
    success = asyncio.run(main())
    sys.exit(0 if success else 1)