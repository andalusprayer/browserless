"""
Browserless.io 新端点客户端
使用正确的production-sfo端点
"""

import asyncio
import os
from playwright.async_api import async_playwright, Page, Browser
from typing import Dict, Any
import aiohttp


class NewBrowserlessClient:
    """使用新production-sfo端点的Browserless客户端"""
    
    def __init__(self, token: str = None):
        self.token = token or os.getenv("BROWSERLESS_TOKEN")
        
        # 新端点信息
        self.new_endpoints = {
            "playwright": "wss://production-sfo.browserless.io",
            "rest_api": "https://production-sfo.browserless.io"
        }
        
        if not self.token:
            raise ValueError("需要设置BROWSERLESS_TOKEN环境变量")
    
    async def get_browser(self, **kwargs) -> Browser:
        """使用新端点获取浏览器实例"""
        playwright = await async_playwright().start()
        
        try:
            # 使用新的production-sfo端点
            ws_url = f"{self.new_endpoints['playwright']}?token={self.token}"
            
            print(f"🔗 连接到新端点: {ws_url}")
            browser = await playwright.chromium.connect_over_cdp(ws_url, **kwargs)
            print("✅ 成功连接到Browserless.io新端点")
            return browser
            
        except Exception as e:
            print(f"❌ 连接失败: {str(e)}")
            await playwright.stop()
            raise
    
    async def test_connection(self) -> Dict[str, Any]:
        """测试新端点连接"""
        try:
            browser = await self.get_browser()
            
            # 测试简单操作
            context = await browser.new_context()
            page = await context.new_page()
            
            # 导航到测试页面
            await page.goto("https://httpbin.org/html", wait_until="networkidle")
            title = await page.title()
            url = page.url
            
            # 清理
            await context.close()
            await browser.close()
            
            return {
                "success": True,
                "result": {
                    "title": title,
                    "url": url,
                    "message": "Browserless.io新端点连接成功！"
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "suggestions": [
                    "检查token是否正确",
                    "确认新端点是否可用",
                    "查看Browserless.io控制台状态"
                ]
            }
    
    async def execute_task(self, task_function, **context_options):
        """执行浏览器任务"""
        browser = await self.get_browser()
        
        try:
            context = await browser.new_context(**context_options)
            page = await context.new_page()
            
            result = await task_function(page)
            
            return {"success": True, "data": result}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            await context.close()
            await browser.close()


# 示例任务函数
async def test_task(page: Page):
    """测试任务"""
    print("🌐 开始执行测试任务...")
    
    # 导航到页面
    await page.goto("https://httpbin.org/html", wait_until="networkidle")
    title = await page.title()
    print(f"📄 页面标题: {title}")
    
    # 获取页面信息
    info = {
        "title": title,
        "url": page.url,
        "timestamp": "2025-11-16 20:36:40",
        "user_agent": await page.evaluate("navigator.userAgent")
    }
    
    print("✅ 测试任务完成")
    return info


async def run_new_endpoint_test():
    """运行新端点测试"""
    print("🚀 测试Browserless.io新端点连接")
    print("=" * 50)
    
    client = NewBrowserlessClient()
    
    # 测试连接
    result = await client.test_connection()
    
    if result["success"]:
        print("🎉 连接成功！")
        print(f"   页面标题: {result['result']['title']}")
        print(f"   页面URL: {result['result']['url']}")
        print(f"   消息: {result['result']['message']}")
        
        # 执行实际任务测试
        print("\n📋 执行实际任务测试...")
        task_result = await client.execute_task(test_task)
        
        if task_result["success"]:
            print("✅ 实际任务执行成功!")
            data = task_result["data"]
            print(f"   标题: {data['title']}")
            print(f"   URL: {data['url']}")
            print(f"   时间戳: {data['timestamp']}")
            print(f"   User Agent: {data['user_agent'][:50]}...")
            return True
        else:
            print(f"❌ 任务执行失败: {task_result['error']}")
            return False
            
    else:
        print(f"❌ 连接测试失败: {result['error']}")
        if "suggestions" in result:
            print("\n💡 建议:")
            for suggestion in result["suggestions"]:
                print(f"   • {suggestion}")
        return False


if __name__ == "__main__":
    success = asyncio.run(run_new_endpoint_test())
    
    if success:
        print("\n🎯 Browserless.io新端点测试成功！")
        print("您的token可以在新端点wss://production-sfo.browserless.io上正常工作")
        print("\n📝 下一步:")
        print("   1. 使用 wss://production-sfo.browserless.io 作为WebSocket端点")
        print("   2. 在您的代码中更新连接URL")
        print("   3. 开始使用Browserless.io服务")
    else:
        print("\n🔧 需要进一步检查")
        print("请查看Browserless.io控制台确认账户状态")