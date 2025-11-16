"""
Browserless.io 立即修复方案
针对502 Bad Gateway和404错误的具体解决方案
"""

import asyncio
import os
import json
from playwright.async_api import async_playwright, Browser
from typing import Dict, Any


class BrowserlessFix:
    """Browserless.io连接修复器"""
    
    def __init__(self):
        self.token = os.getenv("BROWSERLESS_TOKEN")
        
    def check_account_status(self) -> Dict[str, Any]:
        """检查账户和token状态"""
        if not self.token:
            return {
                "status": "error",
                "message": "未设置BROWSERLESS_TOKEN环境变量",
                "action": "设置token: export BROWSERLESS_TOKEN='your_token'"
            }
        
        # 检查token格式
        if len(self.token) < 30:
            return {
                "status": "warning", 
                "message": "Token可能太短",
                "token_length": len(self.token),
                "expected_length": "> 30字符",
                "action": "请检查token是否正确"
            }
        
        return {
            "status": "ok",
            "message": "Token格式正常",
            "token_preview": f"{self.token[:10]}...{self.token[-10:]}"
        }
    
    async def get_correct_browser(self) -> Browser:
        """获取正确的浏览器实例"""
        playwright = await async_playwright().start()
        
        # 尝试多种连接方式
        connection_methods = [
            # 方法1: 直接WebSocket连接
            {
                "name": "direct_ws",
                "url": f"wss://chrome.browserless.io?token={self.token}",
                "timeout": 30000
            },
            # 方法2: 带参数WebSocket
            {
                "name": "params_ws", 
                "url": f"wss://chrome.browserless.io/playwright/chromium?token={self.token}",
                "timeout": 30000
            },
            # 方法3: 备用域名
            {
                "name": "backup_domain",
                "url": f"wss://cloud.browserless.io?token={self.token}",
                "timeout": 30000
            },
            # 方法4: HTTPS转WebSocket
            {
                "name": "https_to_ws",
                "url": f"wss://chrome.browserless.io/playwright?token={self.token}",
                "timeout": 30000
            }
        ]
        
        for method in connection_methods:
            try:
                print(f"🔗 尝试连接方法: {method['name']}")
                
                browser = await playwright.chromium.connect_over_cdp(
                    method["url"], 
                    timeout=method["timeout"]
                )
                
                print(f"✅ 成功使用连接方法: {method['name']}")
                return browser
                
            except Exception as e:
                print(f"❌ 连接方法 {method['name']} 失败: {str(e)}")
                continue
        
        # 如果所有方法都失败
        await playwright.stop()
        raise ConnectionError("无法连接到Browserless.io，请检查token和账户状态")
    
    async def test_simple_task(self) -> Dict[str, Any]:
        """执行简单任务测试"""
        try:
            browser = await self.get_correct_browser()
            
            # 创建上下文和页面
            context = await browser.new_context()
            page = await context.new_page()
            
            # 执行简单测试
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
                    "status": "Browserless.io连接正常"
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "suggestions": [
                    "检查token是否正确",
                    "确认Browserless.io账户有余额",
                    "验证账户状态是否正常"
                ]
            }
    
    def generate_config_report(self) -> str:
        """生成配置报告"""
        account_status = self.check_account_status()
        
        report = f"""
# Browserless.io 配置报告

## 账户状态
- **状态**: {account_status['status']}
- **消息**: {account_status['message']}
- **Token预览**: {account_status.get('token_preview', 'N/A')}

## 环境变量
```bash
export BROWSERLESS_TOKEN="{self.token[:20]}..."  # 隐藏完整token
```

## 下一步行动
1. 验证token: 登录Browserless.io控制台
2. 检查账户余额和使用限制
3. 运行连接测试
4. 如果仍然失败，请联系Browserless.io支持

## 可能的问题
- Token可能已过期
- 账户可能余额不足
- API端点可能发生变化
- 网络防火墙阻止连接
"""
        
        return report


async def run_immediate_fix():
    """运行立即修复流程"""
    print("🚀 Browserless.io 立即修复方案")
    print("=" * 50)
    
    fixer = BrowserlessFix()
    
    # 1. 检查配置
    print("1️⃣ 检查配置...")
    account_status = fixer.check_account_status()
    print(f"   状态: {account_status['status']}")
    print(f"   消息: {account_status['message']}")
    
    if account_status["status"] == "error":
        print(f"\n❌ {account_status['action']}")
        return False
    
    # 2. 执行连接测试
    print("\n2️⃣ 执行连接测试...")
    test_result = await fixer.test_simple_task()
    
    if test_result["success"]:
        print("🎉 连接测试成功!")
        print(f"   页面标题: {test_result['result']['title']}")
        print(f"   页面URL: {test_result['result']['url']}")
        
        # 生成配置报告
        report = fixer.generate_config_report()
        with open("/workspace/browserless_config_report.md", "w", encoding="utf-8") as f:
            f.write(report)
        
        print("\n📊 配置报告已保存: browserless_config_report.md")
        return True
        
    else:
        print("❌ 连接测试失败")
        print(f"   错误: {test_result['error']}")
        
        if "suggestions" in test_result:
            print("\n💡 建议:")
            for suggestion in test_result["suggestions"]:
                print(f"   • {suggestion}")
        
        return False


async def create_working_example():
    """创建一个工作的示例代码"""
    
    working_example = '''
"""
工作版Browserless.io集成示例
这个代码应该可以正常连接到Browserless.io
"""

import asyncio
import os
from playwright.async_api import async_playwright, Page

class WorkingBrowserlessClient:
    def __init__(self):
        self.token = os.getenv("BROWSERLESS_TOKEN")
        if not self.token:
            raise ValueError("请设置BROWSERLESS_TOKEN环境变量")
    
    async def get_browser(self):
        """获取浏览器实例"""
        playwright = await async_playwright().start()
        
        # 尝试多种连接方式
        connection_urls = [
            f"wss://chrome.browserless.io?token={self.token}",
            f"wss://cloud.browserless.io?token={self.token}",
            f"wss://chrome.browserless.io/playwright?token={self.token}"
        ]
        
        for url in connection_urls:
            try:
                browser = await playwright.chromium.connect_over_cdp(url, timeout=30000)
                print(f"成功连接到: {url}")
                return browser
            except Exception as e:
                print(f"连接失败 {url}: {e}")
                continue
        
        raise ConnectionError("无法连接到Browserless.io")
    
    async def execute_task(self, task_func):
        """执行浏览器任务"""
        browser = await self.get_browser()
        
        try:
            context = await browser.new_context()
            page = await context.new_page()
            
            result = await task_func(page)
            
            return {"success": True, "data": result}
            
        finally:
            await context.close()
            await browser.close()

# 使用示例
async def my_task(page: Page):
    await page.goto("https://httpbin.org/html")
    return {"title": await page.title(), "url": page.url}

async def main():
    try:
        client = WorkingBrowserlessClient()
        result = await client.execute_task(my_task)
        
        if result["success"]:
            print(f"任务成功: {result['data']}")
        else:
            print(f"任务失败: {result['error']}")
            
    except Exception as e:
        print(f"错误: {e}")

if __name__ == "__main__":
    asyncio.run(main())
'''
    
    with open("/workspace/working_browserless_example.py", "w", encoding="utf-8") as f:
        f.write(working_example)
    
    print("📝 工作示例代码已创建: working_browserless_example.py")


if __name__ == "__main__":
    # 运行立即修复
    success = asyncio.run(run_immediate_fix())
    
    if success:
        print("\n🎯 Browserless.io修复成功！")
        print("可以开始使用服务了。")
    else:
        print("\n🔧 修复失败，请检查以下内容：")
        print("1. BROWSERLESS_TOKEN是否正确")
        print("2. 账户是否有余额")
        print("3. 网络连接是否正常")
    
    # 创建工作示例
    asyncio.run(create_working_example())