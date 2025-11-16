# Browserless.io 部署指南

## 🌐 概述

Browserless.io是专业的托管Playwright服务平台，让您无需管理服务器即可运行浏览器自动化任务。

## 📋 详细步骤

### 1. 注册Browserless.io账户

1. 访问 [browserless.io](https://browserless.io)
2. 点击"Get Started"注册账户
3. 选择合适的计划：
   - **免费版**: 1000分钟/月，适合测试
   - **基础版**: $20/月 - 10,000分钟，适合小型应用
   - **专业版**: $100/月 - 100,000分钟，适合企业应用

### 2. 获取API Token

1. 登录后进入Dashboard
2. 导航到"Settings" → "API Token"
3. 复制您的API Token

### 3. 配置环境变量

```bash
# 设置环境变量
export BROWSERLESS_TOKEN="your_api_token_here"
export BROWSERLESS_BASE_URL="https://chrome.browserless.io"
```

### 4. 修改现有代码

将原有的`global_browser.py`替换为`global_browser_browserless.py`中的方法。

### 5. 部署选项

#### 选项A：传统服务器部署

```bash
# 安装依赖
pip install -r requirements.browsersless.txt

# 设置环境变量
source .env.browsersless

# 启动应用
python main.py
```

#### 选项B：Docker部署

```bash
# 构建镜像
docker build -f Dockerfile.browsersless -t browserless-app .

# 运行容器
docker run -p 8000:8000 \
  -e BROWSERLESS_TOKEN="your_token" \
  browserless-app
```

#### 选项C：云平台部署

**Railway部署**:
```bash
# 安装Railway CLI
npm install -g @railway/cli

# 部署
railway login
railway init
railway up
```

**Render部署**:
1. 连接GitHub仓库
2. 选择Python运行时
3. 设置环境变量
4. 部署

## 💰 成本分析

### 免费计划（适合开发测试）
- **限制**: 1000分钟/月
- **适用场景**: 个人项目、学习测试
- **成本**: $0

### 基础计划（适合中小型应用）
- **价格**: $20/月
- **包含**: 10,000分钟
- **单价**: $0.002/分钟
- **适用场景**: 轻量级自动化任务

### 专业计划（适合企业应用）
- **价格**: $100/月
- **包含**: 100,000分钟
- **单价**: $0.001/分钟
- **适用场景**: 高频自动化需求

## 🔧 高级配置

### 自定义浏览器选项

```python
from browserless_client import BrowserlessClient

client = BrowserlessClient()

# 自定义浏览器启动参数
browser = await client.get_browser(
    headless=True,
    args=["--no-sandbox", "--disable-dev-shm-usage"]
)

# 创建自定义上下文
context = await browser.new_context(
    viewport={"width": 1920, "height": 1080},
    user_agent="Custom User Agent"
)
```

### 错误处理和重试

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
async def reliable_browser_task(page):
    # 浏览器任务逻辑
    pass
```

### 监控和日志

```python
import structlog

logger = structlog.get_logger()

async def monitor_browser_task():
    start_time = time.time()
    try:
        result = await browser_task()
        logger.info("Task completed", duration=time.time() - start_time)
        return result
    except Exception as e:
        logger.error("Task failed", error=str(e), duration=time.time() - start_time)
        raise
```

## 🚀 最佳实践

### 1. 会话管理
- 复用浏览器会话减少启动时间
- 定期清理无用的会话

### 2. 错误处理
- 实现重试机制
- 记录详细的错误日志
- 设置合理的超时时间

### 3. 性能优化
- 使用无头模式提高性能
- 适当调整视口大小
- 避免不必要的页面加载

### 4. 安全考虑
- 不要在代码中硬编码API token
- 使用环境变量管理敏感信息
- 限制浏览器权限

## 📊 监控和分析

### Browserless.io Dashboard功能
- **实时监控**: 查看当前会话状态
- **使用统计**: 分析API调用情况
- **错误日志**: 监控失败的任务
- **性能指标**: 了解响应时间

### 自定义监控
```python
import time
from datetime import datetime

class BrowserlessMonitor:
    def __init__(self):
        self.start_time = None
        self.session_count = 0
    
    def start_session(self):
        self.start_time = datetime.now()
        self.session_count += 1
    
    def end_session(self):
        if self.start_time:
            duration = datetime.now() - self.start_time
            print(f"Session {self.session_count} took {duration.total_seconds():.2f}s")
    
    def get_usage_stats(self):
        return {
            "total_sessions": self.session_count,
            "last_session_time": self.start_time
        }
```

## 🔍 故障排除

### 常见问题

**1. API Token无效**
```
Error: 401 Unauthorized
Solution: 检查BROWSERLESS_TOKEN环境变量是否正确
```

**2. 连接超时**
```
Error: Connection timeout
Solution: 检查网络连接和防火墙设置
```

**3. 配额超限**
```
Error: Rate limit exceeded
Solution: 升级到更高的计划或优化使用频率
```

**4. 浏览器启动失败**
```
Error: Failed to launch browser
Solution: 检查浏览器参数和权限设置
```

### 调试技巧

```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 添加调试信息
async def debug_browser_session():
    browser = await client.get_browser()
    print(f"Browser created: {browser}")
    
    context = await browser.new_context()
    print(f"Context created: {context}")
    
    page = await context.new_page()
    print(f"Page created: {page}")
    
    # 保持浏览器打开以便调试
    input("Press Enter to close browser...")
    
    await browser.close()
```

## 🎯 总结

Browserless.io为您的浏览器自动化项目提供了：
- ✅ **简单部署** - 无需服务器管理
- ✅ **成本效益** - 按使用量付费
- ✅ **高可用性** - 99.9% SLA保证
- ✅ **全球性能** - CDN加速
- ✅ **专业支持** - 24/7技术支持

选择Browserless.io托管您的项目，可以专注于业务逻辑而非基础设施管理。