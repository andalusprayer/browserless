#!/usr/bin/env python3
"""
Web应用程序 - Browserless.io自动化服务API
"""

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import asyncio
import os
import logging
import json
from pathlib import Path
from main_app import BrowserlessApplication, handle_browser_task

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="Browserless.io自动化服务",
    description="基于Browserless.io的浏览器自动化API服务",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型
class BrowserTask(BaseModel):
    url: str
    selectors: Optional[Dict[str, str]] = None
    wait_time: Optional[int] = 2
    page_id: Optional[str] = "default"
    custom_data: Optional[Dict[str, Any]] = None

class BatchTask(BaseModel):
    tasks: List[BrowserTask]
    parallel: Optional[bool] = True

class HealthResponse(BaseModel):
    status: str
    message: str
    timestamp: str

@app.get("/", response_model=dict)
async def root():
    """根路径，返回服务信息"""
    return {
        "service": "Browserless.io自动化服务",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/health": "健康检查",
            "/api/browser/navigate": "导航到URL",
            "/api/browser/extract": "提取页面内容",
            "/api/browser/task": "执行自定义任务",
            "/api/browser/batch": "批量执行任务",
            "/api/browser/info": "获取浏览器信息"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查端点"""
    return HealthResponse(
        status="healthy",
        message="服务运行正常",
        timestamp=str(asyncio.get_event_loop().time())
    )

@app.post("/api/browser/navigate")
async def navigate_url(task: BrowserTask):
    """导航到指定URL"""
    try:
        task_data = {
            "url": task.url,
            "selectors": task.selectors,
            "wait_time": task.wait_time,
            "page_id": task.page_id
        }
        
        result = await handle_browser_task(task_data)
        return result
        
    except Exception as e:
        logger.error(f"导航任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/browser/extract")
async def extract_content(task: BrowserTask):
    """提取页面内容"""
    try:
        task_data = {
            "url": task.url,
            "selectors": task.selectors,
            "wait_time": task.wait_time,
            "page_id": task.page_id
        }
        
        result = await handle_browser_task(task_data)
        return result
        
    except Exception as e:
        logger.error(f"内容提取失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/browser/task")
async def run_custom_task(task: BrowserTask):
    """执行自定义任务"""
    try:
        task_data = {
            "url": task.url,
            "selectors": task.selectors,
            "wait_time": task.wait_time,
            "page_id": task.page_id,
            "custom_data": task.custom_data
        }
        
        result = await handle_browser_task(task_data)
        return result
        
    except Exception as e:
        logger.error(f"自定义任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/browser/batch")
async def run_batch_tasks(batch_task: BatchTask, background_tasks: BackgroundTasks):
    """批量执行任务"""
    try:
        results = []
        
        if batch_task.parallel:
            # 并行执行任务
            tasks = []
            for i, task in enumerate(batch_task.tasks):
                task_data = {
                    "url": task.url,
                    "selectors": task.selectors,
                    "wait_time": task.wait_time,
                    "page_id": f"batch_{i}"
                }
                tasks.append(handle_browser_task(task_data))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
        else:
            # 串行执行任务
            for i, task in enumerate(batch_task.tasks):
                task_data = {
                    "url": task.url,
                    "selectors": task.selectors,
                    "wait_time": task.wait_time,
                    "page_id": f"batch_{i}"
                }
                try:
                    result = await handle_browser_task(task_data)
                    results.append(result)
                except Exception as e:
                    results.append({"status": "error", "error": str(e)})
        
        return {
            "status": "success",
            "total_tasks": len(batch_task.tasks),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"批量任务失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/browser/info")
async def get_browser_info():
    """获取浏览器信息"""
    app_instance = BrowserlessApplication()
    
    try:
        if not await app_instance.initialize():
            raise HTTPException(status_code=500, detail="无法连接到Browserless.io")
        
        result = await app_instance.get_browser_info()
        return result
        
    except Exception as e:
        logger.error(f"获取浏览器信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await app_instance.close()

@app.get("/api/status")
async def get_service_status():
    """获取服务状态和配置信息"""
    return {
        "status": "running",
        "environment": {
            "browserless_token_set": bool(os.getenv("BROWSERLESS_TOKEN")),
            "python_version": "3.11",
            "playwright_version": "1.40.0"
        },
        "capabilities": [
            "网页导航",
            "内容提取",
            "批量处理",
            "自定义任务",
            "并发执行"
        ]
    }

# 错误处理
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "端点未找到", "message": f"路径 {request.url.path} 不存在"}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    logger.error(f"内部服务器错误: {exc}")
    return {"error": "内部服务器错误", "message": "请检查日志获取详细信息"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "web_app:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=False  # 生产环境中关闭reload
    )