"""
完整可用的Browserless.io客户端
基于新端点 production-sfo.browserless.io
"""

import asyncio
import os
from playwright.async_api import async_playwright, Page, Browser
from typing import Dict, Any, Optional


class BrowserlessClient:
    """完整的Browserless.io客户端 - 专为生产使用设计"""
    
    def __init__(self, token: str = None):
        """
        初始化Browserless客户端
        
        Args:
            token: Browserless API token (默认为环境变量BROWSERLESS_TOKEN)
        """
        self.token = token or os.getenv("BROWSERLESS_TOKEN")
        self.playwright = None
        
        # 新端点配置
        self.endpoints = {
            "websocket": "wss://production-sfo.browserless.io",
            "api": "https://production-sfo.browserless.io"
        }
        
        if not self.token:
            raise ValueError(
                "❌ 需要BROWSERLESS_TOKEN环境变量\n"
                "请设置: export BROWSERLESS_TOKEN='your_token_here'"
            )
    
    async def get_browser(self, **kwargs) -> Browser:
        """
        获取浏览器实例
        使用新的production-sfo端点
        
        Args:
            **kwargs: Playwright连接参数
            
        Returns:
            Browser: 浏览器实例
        """
        if self.playwright is None:
            self.playwright = await async_playwright().start()
        
        try:
            # 使用新端点连接
            ws_url = f"{self.endpoints['websocket']}?token={self.token}"
            
            print(f"🔗 连接到Browserless.io: production-sfo端点")
            browser = await self.playwright.chromium.connect_over_cdp(ws_url, **kwargs)
            
            return browser
            
        except Exception as e:
            print(f"❌ 连接失败: {str(e)}")
            if self.playwright:
                await self.playwright.stop()
                self.playwright = None
            raise ConnectionError(f"无法连接到Browserless.io: {str(e)}")
    
    async def close(self):
        """关闭客户端资源"""
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None
    
    async def new_session(self, **context_options):
        """
        创建新的浏览器会话
        
        Args:
            **context_options: 浏览器上下文选项
            
        Returns:
            tuple: (browser, context, page)
        """
        browser = await self.get_browser()
        context = await browser.new_context(**context_options)
        page = await context.new_page()
        
        return browser, context, page
    
    async def execute_task(self, task_function, **context_options):
        """
        执行浏览器任务（自动管理资源）
        
        Args:
            task_function: 异步任务函数，接收page参数
            **context_options: 浏览器上下文选项
            
        Returns:
            dict: 任务结果
        """
        browser = None
        context = None
        page = None
        
        try:
            browser, context, page = await self.new_session(**context_options)
            result = await task_function(page)
            
            return {
                "success": True,
                "data": result,
                "message": "任务执行成功"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "任务执行失败"
            }
        finally:
            # 确保资源被正确清理
            try:
                if page:
                    await page.close()
                if context:
                    await context.close()
                if browser:
                    await browser.close()
            except Exception:
                pass


# 预定义的常用任务函数
async def simple_navigation(page: Page, url: str):
    """简单导航任务"""
    await page.goto(url, wait_until="networkidle")
    return {
        "title": await page.title(),
        "url": page.url,
        "timestamp": asyncio.get_event_loop().time()
    }


async def screenshot_task(page: Page, url: str):
    """截图任务"""
    await page.goto(url, wait_until="networkidle")
    
    # 截图
    screenshot = await page.screenshot(type="png", full_page=True)
    
    return {
        "title": await page.title(),
        "url": page.url,
        "screenshot_size": len(screenshot),
        "timestamp": asyncio.get_event_loop().time()
    }


async def content_extraction(page: Page, url: str, selector: str = "body"):
    """内容提取任务"""
    await page.goto(url, wait_until="networkidle")
    
    # 提取内容
    content = await page.text_content(selector)
    links = await page.eval_on_selector_all("a[href]", "elements => elements.map(el => el.href)")
    
    return {
        "title": await page.title(),
        "url": page.url,
        "content_length": len(content) if content else 0,
        "links_count": len(links),
        "content_preview": content[:200] + "..." if content and len(content) > 200 else content,
        "timestamp": asyncio.get_event_loop().time()
    }


# 客户端工厂函数
def create_browserless_client(token: str = None) -> BrowserlessClient:
    """创建Browserless客户端实例的工厂函数"""
    return BrowserlessClient(token)


# 上下文管理器
class BrowserlessContext:
    """Browserless客户端的上下文管理器"""
    
    def __init__(self, token: str = None):
        self.client = None
        self.token = token
    
    async def __aenter__(self):
        self.client = BrowserlessClient(self.token)
        return self.client
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client:
            await self.client.close()


# 使用示例
async def example_usage():
    """使用示例"""
    
    # 方法1: 直接使用
    client = BrowserlessClient()
    
    # 执行简单任务
    result = await client.execute_task(
        lambda page: simple_navigation(page, "https://httpbin.org/html")
    )
    
    if result["success"]:
        print(f"✅ 导航成功: {result['data']['title']}")
    else:
        print(f"❌ 导航失败: {result['error']}")
    
    await client.close()
    
    # 方法2: 使用上下文管理器
    async with BrowserlessContext() as client:
        result = await client.execute_task(
            lambda page: screenshot_task(page, "https://example.com")
        )
        
        if result["success"]:
            print(f"✅ 截图成功: {result['data']['screenshot_size']} bytes")
    
    # 方法3: 手动管理资源
    async with BrowserlessClient() as client:
        browser, context, page = await client.new_session()
        
        try:
            await page.goto("https://httpbin.org/json")
            title = await page.title()
            print(f"✅ 手动管理: {title}")
            
        finally:
            await page.close()
            await context.close()
            await browser.close()


if __name__ == "__main__":
    print("🚀 Browserless.io 完整客户端测试")
    print("=" * 50)
    
    # 快速测试
    async def quick_test():
        client = BrowserlessClient()
        
        try:
            result = await client.execute_task(
                lambda page: simple_navigation(page, "https://httpbin.org/html")
            )
            
            if result["success"]:
                print("🎉 测试成功!")
                print(f"   标题: {result['data']['title']}")
                print(f"   URL: {result['data']['url']}")
                return True
            else:
                print(f"❌ 测试失败: {result['error']}")
                return False
                
        finally:
            await client.close()
    
    # 运行测试
    success = asyncio.run(quick_test())
    
    if success:
        print("\n🎯 Browserless.io客户端配置正确！")
        print("📝 您现在可以使用以下方式集成到您的项目中:")
        print("""
# 集成示例
from new_endpoint_browserless import BrowserlessClient

async def my_browser_task():
    client = BrowserlessClient()
    result = await client.execute_task(
        lambda page: simple_navigation(page, "https://your-url.com")
    )
    await client.close()
    return result
        """)
    else:
        print("\n❌ 测试失败，请检查配置")