"""
原始global_browser.py的Browserless.io迁移版本
主要更改：移除本地浏览器启动逻辑，使用Browserless API
"""

import asyncio
import os
from pathlib import Path
from typing import Dict, Any, Optional
from playwright.async_api import Page, Browser
from browserless_client import BrowserlessClient

# 环境配置
_BROWSERLESS_TOKEN = os.environ.get("BROWSERLESS_TOKEN", "")
_BEDROCK_PROJECT = os.environ.get("BEDROCK_PROJECT", "")


def is_bedrock_env() -> bool:
    return _BEDROCK_PROJECT != ""


async def create_browserless_client() -> BrowserlessClient:
    """创建Browserless客户端实例"""
    if not _BROWSERLESS_TOKEN:
        raise ValueError("需要设置BROWSERLESS_TOKEN环境变量")
    
    client = BrowserlessClient(token=_BROWSERLESS_TOKEN)
    return client


async def launch_browserless_chrome(headless: bool = False, **kwargs):
    """
    使用Browserless.io启动Chrome浏览器会话
    
    Args:
        headless: 是否无头模式（Browserless默认无头）
        **kwargs: 其他浏览器选项
    """
    try:
        client = await create_browserless_client()
        
        # Browserless默认是无头模式，无需传递headless参数
        browser = await client.get_browser(**kwargs)
        
        print("✅ Browserless浏览器启动成功")
        return browser
        
    except Exception as e:
        print(f"❌ Browserless浏览器启动失败: {str(e)}")
        raise


async def handle_new_page(page: Page):
    """
    处理新页面事件的统一方法
    """
    print(f"📄 新页面创建: {page.url}")


async def create_browserless_context_and_page():
    """
    创建Browserless浏览器上下文和页面
    """
    try:
        client = await create_browserless_client()
        
        # 定义浏览器任务
        async def browser_task(page: Page) -> Dict[str, Any]:
            """浏览器任务函数"""
            
            # 监听新页面事件
            page.on("page", handle_new_page)
            
            # 处理已有页面
            await handle_new_page(page)
            
            return {
                "status": "success",
                "message": "Browserless上下文创建成功"
            }
        
        # 执行浏览器任务
        result = await client.execute_browser_task(
            browser_task,
            viewport={"width": 1280, "height": 720}
        )
        
        if result["success"]:
            print("✅ Browserless会话初始化完成")
            return result["data"]
        else:
            raise Exception(result["error"])
            
    except Exception as e:
        print(f"❌ Browserless会话创建失败: {str(e)}")
        raise


# 新的API接口 - 兼容原有代码结构
async def get_browserless_browser():
    """获取浏览器实例（兼容原有接口）"""
    return await launch_browserless_chrome()


async def test_browserless_integration():
    """测试Browserless集成"""
    try:
        print("🔧 测试Browserless集成...")
        
        # 测试浏览器连接
        browser = await launch_browserless_chrome()
        context = await browser.new_context()
        page = await context.new_page()
        
        # 简单的导航测试
        await page.goto("https://httpbin.org/html")
        title = await page.title()
        
        # 清理
        await context.close()
        await browser.close()
        
        print(f"✅ Browserless集成测试成功 - 页面标题: {title}")
        return True
        
    except Exception as e:
        print(f"❌ Browserless集成测试失败: {str(e)}")
        return False


if __name__ == "__main__":
    # 运行集成测试
    result = asyncio.run(test_browserless_integration())
    if result:
        print("🎉 Browserless集成配置完成！")
    else:
        print("⚠️ 请检查BROWSERLESS_TOKEN配置")