"""
Browserless.io 集成客户端
将现有的Playwright代码迁移到Browserless.io平台
"""

import asyncio
import json
import os
from typing import Dict, Any, Optional
from playwright.async_api import async_playwright, Page, Browser
import aiohttp


class BrowserlessClient:
    """Browserless.io API客户端"""
    
    def __init__(self, token: str = None, base_url: str = None):
        """
        初始化Browserless客户端
        
        Args:
            token: Browserless API token
            base_url: Browserless服务地址
        """
        self.token = token or os.getenv("BROWSERLESS_TOKEN")
        self.base_url = base_url or os.getenv("BROWSERLESS_BASE_URL", "https://chrome.browserless.io")
        
        if not self.token:
            raise ValueError("BROWSERLESS_TOKEN 环境变量或token参数是必需的")
    
    async def get_browser(self, **kwargs) -> Browser:
        """
        从Browserless获取浏览器实例
        
        Args:
            **kwargs: Playwright启动参数
        """
        # 构建连接到Browserless的URL
        connect_url = f"{self.base_url}/playwright/chromium"
        
        async with async_playwright() as p:
            browser = await p.chromium.connect_over_cdp(connect_url, **kwargs)
            return browser
    
    async def create_context_with_options(self, **options) -> Dict[str, Any]:
        """
        创建浏览器上下文配置
        
        Args:
            **options: 浏览器上下文选项
        """
        default_options = {
            "viewport": {"width": 1280, "height": 720},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        default_options.update(options)
        
        return default_options
    
    async def execute_browser_task(self, task_function, **context_options):
        """
        在Browserless浏览器中执行任务
        
        Args:
            task_function: 要执行的异步函数
            **context_options: 浏览器上下文选项
        """
        browser = await self.get_browser()
        context_options = await self.create_context_with_options(**context_options)
        context = await browser.new_context(**context_options)
        page = await context.new_page()
        
        try:
            # 执行用户任务
            result = await task_function(page)
            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            await context.close()


# 示例任务函数
async def example_browser_task(page: Page):
    """示例浏览器任务"""
    
    # 导航到网站
    await page.goto("https://example.com")
    
    # 等待页面加载
    await page.wait_for_load_state("networkidle")
    
    # 获取页面标题
    title = await page.title()
    
    # 截图
    screenshot = await page.screenshot()
    
    # 获取页面内容
    content = await page.text_content("body")
    
    return {
        "title": title,
        "screenshot_size": len(screenshot),
        "content_length": len(content) if content else 0
    }


async def setup_browserless_from_env():
    """从环境变量设置Browserless客户端"""
    return BrowserlessClient()


async def simple_browser_test():
    """简单的浏览器测试示例"""
    try:
        client = await setup_browserless_from_env()
        
        # 执行测试任务
        result = await client.execute_browser_task(example_browser_task)
        
        print("Browserless测试结果:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        
        return result
    except Exception as e:
        print(f"Browserless测试失败: {e}")
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    # 测试运行
    asyncio.run(simple_browser_test())