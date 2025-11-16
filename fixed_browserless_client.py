"""
修复版Browserless.io客户端
解决API连接和域名问题
"""

import asyncio
import json
import os
from typing import Dict, Any, Optional
from playwright.async_api import async_playwright, Page, Browser
import aiohttp
import logging

# 设置日志
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class BrowserlessClient:
    """修复版Browserless.io API客户端"""
    
    def __init__(self, token: str = None):
        """
        初始化修复版Browserless客户端
        
        Args:
            token: Browserless API token
        """
        self.token = token or os.getenv("BROWSERLESS_TOKEN")
        
        # 尝试多个可能的端点
        self.possible_endpoints = [
            "wss://chrome.browserless.io",
            "wss://cloud.browserless.io", 
            "https://chrome.browserless.io",
            "https://cloud.browserless.io"
        ]
        
        if not self.token:
            raise ValueError("BROWSERLESS_TOKEN 环境变量是必需的")
    
    async def get_browser(self, **kwargs) -> Browser:
        """
        从Browserless获取浏览器实例 - 使用多种连接方式尝试
        """
        playwright = await async_playwright().start()
        
        # 尝试WebSocket连接（Browserless主要使用WebSocket）
        for endpoint in self.possible_endpoints:
            try:
                logger.info(f"尝试连接到端点: {endpoint}")
                
                # 构建完整的WebSocket URL
                if endpoint.startswith("wss://"):
                    ws_url = f"{endpoint}?token={self.token}"
                else:
                    ws_url = f"wss://{endpoint.replace('https://', '')}?token={self.token}"
                
                browser = await playwright.chromium.connect_over_cdp(ws_url, **kwargs)
                logger.info(f"成功连接到: {endpoint}")
                return browser
                
            except Exception as e:
                logger.warning(f"端点 {endpoint} 连接失败: {str(e)}")
                continue
        
        # 如果所有端点都失败，尝试HTTP连接
        logger.info("尝试HTTP连接方式...")
        
        for endpoint in self.possible_endpoints:
            try:
                if endpoint.startswith("https://"):
                    # 尝试HTTP API连接
                    async with aiohttp.ClientSession() as session:
                        headers = {
                            "Authorization": f"Bearer {self.token}",
                            "Content-Type": "application/json"
                        }
                        
                        # 测试API连接
                        async with session.get(f"{endpoint}/playwright/health", headers=headers) as response:
                            if response.status == 200:
                                logger.info(f"API健康检查成功: {endpoint}")
                                break
                
            except Exception as e:
                logger.warning(f"API连接测试失败 {endpoint}: {str(e)}")
                continue
        
        # 如果所有连接都失败，抛出异常
        raise ConnectionError("无法连接到任何Browserless.io端点")
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        测试多种连接方式
        """
        results = {}
        
        # 测试1: 直接HTTP健康检查
        for endpoint in ["https://chrome.browserless.io", "https://cloud.browserless.io"]:
            try:
                async with aiohttp.ClientSession() as session:
                    headers = {
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json"
                    }
                    
                    async with session.get(f"{endpoint}/health", headers=headers) as response:
                        results[f"health_check_{endpoint}"] = {
                            "status": response.status,
                            "success": response.status == 200
                        }
                        
            except Exception as e:
                results[f"health_check_{endpoint}"] = {
                    "status": "error",
                    "error": str(e),
                    "success": False
                }
        
        # 测试2: WebSocket连接
        try:
            playwright = await async_playwright().start()
            for endpoint in self.possible_endpoints:
                try:
                    if endpoint.startswith("wss://"):
                        ws_url = f"{endpoint}?token={self.token}"
                    else:
                        ws_url = f"wss://{endpoint.replace('https://', '')}?token={self.token}"
                    
                    browser = await playwright.chromium.connect_over_cdp(ws_url, timeout=5000)
                    await browser.close()
                    results[f"websocket_{endpoint}"] = {
                        "status": "success",
                        "success": True
                    }
                    break  # 成功就跳出
                    
                except Exception as e:
                    results[f"websocket_{endpoint}"] = {
                        "status": "error", 
                        "error": str(e),
                        "success": False
                    }
            
            await playwright.stop()
            
        except Exception as e:
            results["websocket_tests"] = {
                "status": "error",
                "error": str(e),
                "success": False
            }
        
        return results
    
    async def execute_browser_task(self, task_function, **context_options):
        """
        在Browserless浏览器中执行任务
        """
        browser = await self.get_browser()
        
        try:
            context = await browser.new_context(**context_options)
            page = await context.new_page()
            
            result = await task_function(page)
            
            await context.close()
            
            return {"success": True, "data": result}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        finally:
            await browser.close()


async def test_all_connections():
    """测试所有可能的连接方式"""
    client = BrowserlessClient()
    
    print("🔍 开始连接测试...")
    results = await client.test_connection()
    
    print("\n📊 连接测试结果:")
    for test_name, result in results.items():
        status = "✅" if result["success"] else "❌"
        print(f"{status} {test_name}: {result['status']}")
        if "error" in result:
            print(f"   错误: {result['error']}")
    
    return results


# 示例任务函数
async def simple_test_task(page: Page):
    """简单的测试任务"""
    await page.goto("https://httpbin.org/html")
    title = await page.title()
    return {"title": title, "url": page.url}


async def run_fixed_test():
    """运行修复版测试"""
    try:
        print("🚀 运行Browserless.io连接测试...")
        
        # 先测试连接
        connection_results = await test_all_connections()
        
        # 检查是否有成功的连接
        success_count = sum(1 for r in connection_results.values() if r.get("success", False))
        
        if success_count == 0:
            print("❌ 所有连接测试都失败了")
            print("\n💡 建议:")
            print("1. 检查API token是否正确")
            print("2. 确认Browserless.io账户状态")
            print("3. 查看Browserless.io控制台获取正确的API端点")
            return False
        
        print(f"\n✅ 找到 {success_count} 个可用连接")
        
        # 如果有可用连接，执行实际测试
        if success_count > 0:
            print("\n🌐 执行实际浏览器任务...")
            client = BrowserlessClient()
            
            result = await client.execute_browser_task(simple_test_task)
            
            if result["success"]:
                print(f"🎉 浏览器任务成功! 页面标题: {result['data']['title']}")
                return True
            else:
                print(f"❌ 浏览器任务失败: {result['error']}")
                return False
        
    except Exception as e:
        print(f"❌ 测试过程中出错: {str(e)}")
        return False


if __name__ == "__main__":
    # 检查环境变量
    if not os.getenv("BROWSERLESS_TOKEN"):
        print("⚠️ 请先设置 BROWSERLESS_TOKEN 环境变量")
        print("export BROWSERLESS_TOKEN='your_token_here'")
        exit(1)
    
    # 运行测试
    success = asyncio.run(run_fixed_test())
    
    if success:
        print("\n🎯 Browserless.io连接成功! 可以开始使用服务了")
    else:
        print("\n🔧 连接失败，请检查API token和账户状态")