"""
完整的Browserless.io集成示例
展示从设置到部署的完整流程
"""

import asyncio
import json
import time
import os
from typing import Dict, Any, List
from pathlib import Path
from playwright.async_api import Page
from browserless_client import BrowserlessClient


class BrowserlessApp:
    """Browserless.io集成应用示例"""
    
    def __init__(self):
        self.client = None
        self.session_stats = {
            "total_sessions": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "total_execution_time": 0
        }
    
    async def initialize(self):
        """初始化Browserless客户端"""
        try:
            self.client = BrowserlessClient()
            print("✅ Browserless客户端初始化成功")
            return True
        except Exception as e:
            print(f"❌ 客户端初始化失败: {e}")
            return False
    
    async def run_single_task(self, task_name: str, url: str, **kwargs):
        """运行单个浏览器任务"""
        start_time = time.time()
        self.session_stats["total_sessions"] += 1
        
        try:
            print(f"🚀 开始执行任务: {task_name}")
            
            # 定义任务逻辑
            async def browser_task(page: Page):
                await page.goto(url, wait_until="networkidle")
                title = await page.title()
                
                # 获取页面信息
                page_info = {
                    "title": title,
                    "url": page.url,
                    "timestamp": time.time(),
                    "user_agent": await page.evaluate("navigator.userAgent")
                }
                
                # 截图（如果需要）
                if kwargs.get("take_screenshot", False):
                    screenshot_path = f"screenshots/{task_name}_{int(time.time())}.png"
                    Path("screenshots").mkdir(exist_ok=True)
                    await page.screenshot(path=screenshot_path)
                    page_info["screenshot_path"] = screenshot_path
                
                # 获取页面内容（可选）
                if kwargs.get("extract_content", False):
                    content = await page.text_content("body")
                    page_info["content_length"] = len(content) if content else 0
                
                return page_info
            
            # 执行任务
            result = await self.client.execute_browser_task(
                browser_task,
                viewport={"width": 1280, "height": 720}
            )
            
            if result["success"]:
                self.session_stats["successful_tasks"] += 1
                execution_time = time.time() - start_time
                self.session_stats["total_execution_time"] += execution_time
                
                print(f"✅ 任务 '{task_name}' 执行成功")
                print(f"   - 页面标题: {result['data']['title']}")
                print(f"   - 执行时间: {execution_time:.2f}秒")
                return result["data"]
            else:
                self.session_stats["failed_tasks"] += 1
                print(f"❌ 任务 '{task_name}' 执行失败: {result['error']}")
                return None
                
        except Exception as e:
            self.session_stats["failed_tasks"] += 1
            print(f"❌ 任务执行异常: {e}")
            return None
    
    async def run_batch_tasks(self, tasks: List[Dict[str, Any]]):
        """批量执行浏览器任务"""
        print(f"🔄 开始批量执行 {len(tasks)} 个任务...")
        
        results = []
        for i, task in enumerate(tasks, 1):
            print(f"\n--- 任务 {i}/{len(tasks)} ---")
            result = await self.run_single_task(
                task_name=task["name"],
                url=task["url"],
                **task.get("options", {})
            )
            results.append({
                "task": task["name"],
                "result": result,
                "success": result is not None
            })
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取会话统计信息"""
        avg_time = (
            self.session_stats["total_execution_time"] / 
            max(self.session_stats["total_sessions"], 1)
        )
        
        success_rate = (
            self.session_stats["successful_tasks"] / 
            max(self.session_stats["total_sessions"], 1) * 100
        )
        
        return {
            **self.session_stats,
            "average_execution_time": round(avg_time, 2),
            "success_rate": round(success_rate, 2),
            "timestamp": time.time()
        }


async def demo_single_task():
    """演示单个任务执行"""
    print("=" * 50)
    print("Browserless.io 单任务演示")
    print("=" * 50)
    
    app = BrowserlessApp()
    
    if not await app.initialize():
        return
    
    # 执行单个任务
    result = await app.run_single_task(
        task_name="example_page",
        url="https://httpbin.org/html",
        take_screenshot=True,
        extract_content=True
    )
    
    if result:
        print("\n📊 任务结果:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 显示统计信息
    stats = app.get_statistics()
    print("\n📈 统计信息:")
    print(json.dumps(stats, indent=2, ensure_ascii=False))


async def demo_batch_tasks():
    """演示批量任务执行"""
    print("=" * 50)
    print("Browserless.io 批量任务演示")
    print("=" * 50)
    
    app = BrowserlessApp()
    
    if not await app.initialize():
        return
    
    # 定义批量任务
    tasks = [
        {
            "name": "httpbin_html",
            "url": "https://httpbin.org/html",
            "options": {"take_screenshot": True}
        },
        {
            "name": "httpbin_json",
            "url": "https://httpbin.org/json",
            "options": {"extract_content": True}
        },
        {
            "name": "httpbin_user_agent",
            "url": "https://httpbin.org/user-agent",
            "options": {"extract_content": True}
        }
    ]
    
    # 执行批量任务
    results = await app.run_batch_tasks(tasks)
    
    # 保存结果到文件
    output_file = "batch_results.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": time.time(),
            "total_tasks": len(tasks),
            "results": results,
            "statistics": app.get_statistics()
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 结果已保存到: {output_file}")
    
    # 显示汇总信息
    successful = sum(1 for r in results if r["success"])
    print(f"\n📊 批量任务完成: {successful}/{len(tasks)} 成功")


async def demo_performance_test():
    """性能测试演示"""
    print("=" * 50)
    print("Browserless.io 性能测试")
    print("=" * 50)
    
    app = BrowserlessApp()
    
    if not await app.initialize():
        return
    
    # 创建简单任务
    simple_tasks = [
        {"name": f"test_task_{i}", "url": "https://httpbin.org/html"}
        for i in range(5)
    ]
    
    print(f"⚡ 执行 {len(simple_tasks)} 个并发任务测试...")
    start_time = time.time()
    
    # 并发执行任务
    tasks_coroutines = [
        app.run_single_task(task["name"], task["url"])
        for task in simple_tasks
    ]
    
    results = await asyncio.gather(*tasks_coroutines, return_exceptions=True)
    
    total_time = time.time() - start_time
    
    # 分析结果
    successful = sum(1 for r in results if r is not None)
    print(f"\n🚀 性能测试结果:")
    print(f"   - 总任务数: {len(simple_tasks)}")
    print(f"   - 成功任务: {successful}")
    print(f"   - 总用时: {total_time:.2f}秒")
    print(f"   - 平均每任务: {total_time/len(simple_tasks):.2f}秒")
    print(f"   - 每秒任务数: {len(simple_tasks)/total_time:.2f}")


async def main():
    """主函数 - 运行所有演示"""
    print("🌐 Browserless.io 完整演示程序")
    print("请选择演示模式:")
    print("1. 单任务演示")
    print("2. 批量任务演示")
    print("3. 性能测试演示")
    print("4. 全部演示")
    
    try:
        choice = input("\n请输入选择 (1-4): ").strip()
        
        if choice == "1":
            await demo_single_task()
        elif choice == "2":
            await demo_batch_tasks()
        elif choice == "3":
            await demo_performance_test()
        elif choice == "4":
            print("\n🎬 全部演示模式")
            await demo_single_task()
            print("\n" + "="*60 + "\n")
            await demo_batch_tasks()
            print("\n" + "="*60 + "\n")
            await demo_performance_test()
        else:
            print("❌ 无效选择")
            
    except KeyboardInterrupt:
        print("\n\n👋 演示已中断")
    except Exception as e:
        print(f"\n❌ 演示出错: {e}")


if __name__ == "__main__":
    # 检查环境变量
    if not os.getenv("BROWSERLESS_TOKEN"):
        print("⚠️ 请先设置 BROWSERLESS_TOKEN 环境变量")
        print("export BROWSERLESS_TOKEN='your_token_here'")
        exit(1)
    
    # 运行演示
    asyncio.run(main())