#!/usr/bin/env python3
"""
主应用程序 - 使用Browserless.io的浏览器自动化服务
"""

import asyncio
import os
from pathlib import Path
import json
from typing import Dict, Any

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

# 导入你的外部API模块
import sys
sys.path.append(str(Path(__file__).parent))

# 设置日志
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BrowserlessApplication:
    def __init__(self):
        self.browser: Browser = None
        self.context: BrowserContext = None
        self.pages: Dict[str, Page] = {}
        
    async def initialize(self):
        """初始化浏览器连接"""
        token = os.getenv("BROWSERLESS_TOKEN")
        if not token:
            raise ValueError("BROWSERLESS_TOKEN 环境变量未设置")
            
        ws_endpoint = f"wss://production-sfo.browserless.io?token={token}"
        logger.info("正在连接到Browserless.io...")
        
        try:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.connect_over_cdp(
                ws_endpoint, 
                timeout=30000
            )
            
            # 创建新的浏览器上下文
            self.context = await self.browser.new_context(
                viewport={"width": 1280, "height": 720},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            )
            
            logger.info("✅ Browserless.io连接成功")
            return True
            
        except Exception as e:
            logger.error(f"❌ Browserless.io连接失败: {e}")
            return False
    
    async def create_page(self, page_id: str = "default") -> Page:
        """创建新页面"""
        if page_id not in self.pages:
            page = await self.context.new_page()
            self.pages[page_id] = page
            logger.info(f"✅ 创建新页面: {page_id}")
        return self.pages[page_id]
    
    async def navigate_to_url(self, url: str, page_id: str = "default") -> Dict[str, Any]:
        """导航到指定URL"""
        page = await self.create_page(page_id)
        
        try:
            logger.info(f"正在导航到: {url}")
            response = await page.goto(url, timeout=30000)
            
            result = {
                "status": "success",
                "url": page.url,
                "title": await page.title(),
                "status_code": response.status if response else None
            }
            
            logger.info(f"✅ 成功导航到: {url}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 导航失败: {e}")
            return {
                "status": "error",
                "error": str(e),
                "url": url
            }
    
    async def extract_content(self, selectors: Dict[str, str], page_id: str = "default") -> Dict[str, Any]:
        """提取页面内容"""
        page = await self.create_page(page_id)
        
        try:
            content = {}
            for key, selector in selectors.items():
                elements = await page.query_selector_all(selector)
                if elements:
                    if len(elements) == 1:
                        content[key] = await elements[0].text_content()
                    else:
                        content[key] = [await el.text_content() for el in elements]
                else:
                    content[key] = None
                    
            return {"status": "success", "content": content}
            
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def run_task(self, task_config: Dict[str, Any]) -> Dict[str, Any]:
        """运行自定义任务"""
        try:
            # 导航到页面
            if "url" in task_config:
                nav_result = await self.navigate_to_url(
                    task_config["url"], 
                    task_config.get("page_id", "default")
                )
                
                if nav_result["status"] != "success":
                    return nav_result
            
            # 等待页面加载
            if "wait_time" in task_config:
                await asyncio.sleep(task_config["wait_time"])
            
            # 提取内容
            if "selectors" in task_config:
                content_result = await self.extract_content(
                    task_config["selectors"],
                    task_config.get("page_id", "default")
                )
                return content_result
            
            return {"status": "success", "message": "任务完成"}
            
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def get_browser_info(self) -> Dict[str, Any]:
        """获取浏览器信息"""
        try:
            page = await self.create_page("info")
            info = {
                "user_agent": await page.evaluate("navigator.userAgent"),
                "url": page.url,
                "title": await page.title(),
                "viewport": await page.evaluate("""
                    () => ({
                        width: window.innerWidth,
                        height: window.innerHeight
                    })
                """)
            }
            return {"status": "success", "browser_info": info}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    async def close(self):
        """关闭浏览器连接"""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            logger.info("✅ 浏览器连接已关闭")
        except Exception as e:
            logger.error(f"关闭浏览器时出错: {e}")

# API路由函数（适用于Web框架）
async def handle_browser_task(task_data: Dict[str, Any]) -> Dict[str, Any]:
    """处理浏览器任务请求"""
    app = BrowserlessApplication()
    
    try:
        # 初始化连接
        if not await app.initialize():
            return {"status": "error", "message": "无法连接到Browserless.io"}
        
        # 执行任务
        result = await app.run_task(task_data)
        
        return result
        
    finally:
        await app.close()

async def run_demo():
    """运行演示"""
    app = BrowserlessApplication()
    
    try:
        # 初始化
        if not await app.initialize():
            return
        
        # 示例任务1: 访问百度
        task1 = {
            "url": "https://www.baidu.com",
            "page_id": "baidu",
            "selectors": {
                "title": "title",
                "search_box": "#kw"
            },
            "wait_time": 2
        }
        
        result1 = await app.run_task(task1)
        print(f"百度任务结果: {json.dumps(result1, ensure_ascii=False, indent=2)}")
        
        # 示例任务2: 访问GitHub
        task2 = {
            "url": "https://github.com",
            "page_id": "github",
            "selectors": {
                "title": "title",
                "search": "input[name='q']"
            },
            "wait_time": 2
        }
        
        result2 = await app.run_task(task2)
        print(f"GitHub任务结果: {json.dumps(result2, ensure_ascii=False, indent=2)}")
        
        # 获取浏览器信息
        browser_info = await app.get_browser_info()
        print(f"浏览器信息: {json.dumps(browser_info, ensure_ascii=False, indent=2)}")
        
    finally:
        await app.close()

if __name__ == "__main__":
    print("🚀 启动Browserless.io浏览器自动化应用")
    print("📝 运行演示任务...")
    
    # 检查环境变量
    token = os.getenv("BROWSERLESS_TOKEN")
    if not token:
        print("❌ 错误: 请设置BROWSERLESS_TOKEN环境变量")
        print("例如: export BROWSERLESS_TOKEN='your_token_here'")
        exit(1)
    
    # 运行演示
    asyncio.run(run_demo())