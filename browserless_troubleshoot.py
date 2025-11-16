"""
Browserless.io 问题诊断工具
帮助快速定位和解决API连接问题
"""

import asyncio
import os
import json
import aiohttp
from typing import Dict, List, Any
from playwright.async_api import async_playwright


class BrowserlessDiagnostic:
    """Browserless.io连接问题诊断工具"""
    
    def __init__(self):
        self.token = os.getenv("BROWSERLESS_TOKEN")
        self.known_endpoints = [
            "https://chrome.browserless.io",
            "https://cloud.browserless.io",
            "https://api.browserless.io"
        ]
        self.websocket_endpoints = [
            "wss://chrome.browserless.io",
            "wss://cloud.browserless.io"
        ]
        
    async def check_token_format(self) -> Dict[str, Any]:
        """检查API token格式"""
        result = {
            "exists": bool(self.token),
            "format": "unknown",
            "length": len(self.token) if self.token else 0,
            "prefix": self.token[:10] if self.token else ""
        }
        
        if self.token:
            # 检查token格式（通常Base64格式）
            if len(self.token) > 30:
                result["format"] = "likely_valid"
            else:
                result["format"] = "too_short"
        
        return result
    
    async def check_network_connectivity(self) -> Dict[str, Any]:
        """检查网络连通性"""
        results = {}
        
        for endpoint in self.known_endpoints:
            try:
                async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                    async with session.get(endpoint, ssl=False) as response:
                        results[endpoint] = {
                            "status_code": response.status,
                            "reachable": True,
                            "response_time": "fast"
                        }
            except Exception as e:
                results[endpoint] = {
                    "error": str(e),
                    "reachable": False,
                    "status_code": None
                }
        
        return results
    
    async def test_api_endpoints(self) -> Dict[str, Any]:
        """测试API端点"""
        results = {}
        
        for endpoint in self.known_endpoints:
            # 测试各种可能的API路径
            api_paths = [
                "/health",
                "/api/health", 
                "/playwright/health",
                "/status",
                "/api/v1/health"
            ]
            
            endpoint_results = {}
            
            for path in api_paths:
                try:
                    url = f"{endpoint}{path}"
                    headers = {
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json"
                    }
                    
                    async with aiohttp.ClientSession() as session:
                        async with session.get(url, headers=headers) as response:
                            endpoint_results[path] = {
                                "status_code": response.status,
                                "accessible": True,
                                "response": await response.text()[:200]  # 前200字符
                            }
                            
                except Exception as e:
                    endpoint_results[path] = {
                        "error": str(e),
                        "accessible": False,
                        "status_code": None
                    }
            
            results[endpoint] = endpoint_results
        
        return results
    
    async def test_websocket_connections(self) -> Dict[str, Any]:
        """测试WebSocket连接"""
        results = {}
        
        playwright = await async_playwright().start()
        
        for ws_endpoint in self.websocket_endpoints:
            try:
                # 构建WebSocket URL
                if "?" not in ws_endpoint:
                    ws_url = f"{ws_endpoint}?token={self.token}"
                else:
                    ws_url = f"{ws_endpoint}&token={self.token}"
                
                browser = await playwright.chromium.connect_over_cdp(
                    ws_url, 
                    timeout=5000
                )
                
                results[ws_endpoint] = {
                    "success": True,
                    "error": None,
                    "connection_established": True
                }
                
                await browser.close()
                break  # 成功就退出
                
            except Exception as e:
                results[ws_endpoint] = {
                    "success": False,
                    "error": str(e),
                    "connection_established": False
                }
        
        await playwright.stop()
        return results
    
    async def check_account_status(self) -> Dict[str, Any]:
        """检查账户状态（通过可用的公开信息）"""
        result = {
            "token_present": bool(self.token),
            "token_format_valid": False,
            "recommendations": []
        }
        
        if not self.token:
            result["recommendations"].append("设置BROWSERLESS_TOKEN环境变量")
        
        if self.token and len(self.token) < 30:
            result["recommendations"].append("Token长度似乎太短，请检查是否正确")
        
        if self.token and len(self.token) > 30:
            result["token_format_valid"] = True
        
        return result
    
    async def run_full_diagnostic(self) -> Dict[str, Any]:
        """运行完整诊断"""
        print("🔍 开始Browserless.io连接诊断...")
        print("=" * 60)
        
        # 1. 检查token
        print("1️⃣ 检查API Token...")
        token_check = await self.check_token_format()
        print(f"   Token存在: {token_check['exists']}")
        print(f"   Token长度: {token_check['length']}")
        print(f"   Token格式: {token_check['format']}")
        
        # 2. 检查网络连通性
        print("\n2️⃣ 检查网络连通性...")
        network_check = await self.check_network_connectivity()
        for endpoint, result in network_check.items():
            status = "✅" if result["reachable"] else "❌"
            print(f"   {status} {endpoint}: {result.get('status_code', '连接失败')}")
        
        # 3. 测试API端点
        print("\n3️⃣ 测试API端点...")
        api_results = await self.test_api_endpoints()
        
        for endpoint, paths in api_results.items():
            print(f"   端点: {endpoint}")
            for path, result in paths.items():
                status = "✅" if result["accessible"] else "❌"
                print(f"     {status} {path}: {result.get('status_code', '失败')}")
        
        # 4. 测试WebSocket连接
        print("\n4️⃣ 测试WebSocket连接...")
        ws_results = await self.test_websocket_connections()
        for endpoint, result in ws_results.items():
            status = "✅" if result["success"] else "❌"
            print(f"   {status} {endpoint}: {'连接成功' if result['success'] else result['error']}")
        
        # 5. 账户状态检查
        print("\n5️⃣ 账户状态检查...")
        account_check = await self.check_account_status()
        if account_check["recommendations"]:
            for rec in account_check["recommendations"]:
                print(f"   💡 {rec}")
        
        # 总结
        print("\n" + "=" * 60)
        print("📊 诊断总结:")
        
        all_results = {
            "token_check": token_check,
            "network_check": network_check,
            "api_results": api_results,
            "ws_results": ws_results,
            "account_check": account_check
        }
        
        # 检查是否有成功的连接
        success_count = 0
        for ws_result in ws_results.values():
            if ws_result["success"]:
                success_count += 1
                break
        
        for endpoint_results in api_results.values():
            for path_result in endpoint_results.values():
                if path_result.get("accessible", False):
                    success_count += 1
                    break
        
        if success_count > 0:
            print(f"🎉 找到 {success_count} 个可用连接!")
            print("✅ Browserless.io可以正常使用")
        else:
            print("❌ 没有找到可用的连接")
            print("💡 建议检查:")
            print("   1. API token是否正确和有效")
            print("   2. Browserless.io账户是否有余额")
            print("   3. 是否需要在浏览器中登录确认账户")
            print("   4. 检查Browserless.io状态页面")
        
        return all_results
    
    def generate_fix_script(self, results: Dict[str, Any]) -> str:
        """生成修复脚本建议"""
        fix_script = """#!/bin/bash
# Browserless.io连接修复脚本

echo "🔧 应用Browserless.io连接修复..."

# 检查并设置token
if [ -z "$BROWSERLESS_TOKEN" ]; then
    echo "请设置您的Browserless.io API Token:"
    echo "export BROWSERLESS_TOKEN='your_token_here'"
    exit 1
fi

echo "✅ Token已设置"

# 测试连接
python3 browserless_diagnostic.py

echo "🎯 如果连接成功，您可以开始使用Browserless.io服务！"
"""
        
        return fix_script


async def quick_test():
    """快速测试"""
    token = os.getenv("BROWSERLESS_TOKEN")
    
    if not token:
        print("⚠️ 请先设置环境变量:")
        print("export BROWSERLESS_TOKEN='your_token_here'")
        return False
    
    print(f"🔑 检测到Token: {token[:10]}...{token[-10:]}")
    
    diagnostic = BrowserlessDiagnostic()
    results = await diagnostic.run_full_diagnostic()
    
    return results


if __name__ == "__main__":
    # 运行完整诊断
    diagnostic = BrowserlessDiagnostic()
    results = asyncio.run(diagnostic.run_full_diagnostic())
    
    # 生成修复脚本
    fix_script = diagnostic.generate_fix_script(results)
    with open("/workspace/fix_browserless.sh", "w") as f:
        f.write(fix_script)
    
    print(f"\n📝 修复脚本已生成: fix_browserless.sh")