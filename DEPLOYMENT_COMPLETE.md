# 🚀 项目部署指南

## 📋 项目概述

你的Python浏览器自动化项目现在可以部署到云平台了！我们已经：

✅ **解决了Browserless.io集成问题**
- 旧端点 `chrome.browserless.io` 已废弃
- 新端点 `wss://production-sfo.browserless.io` 正常工作
- 你的API Token已经验证有效

✅ **创建了生产就绪的代码**
- `main_app.py` - 核心浏览器自动化应用
- `web_app.py` - FastAPI Web服务
- `Dockerfile` - 容器化配置
- `requirements.txt` - 依赖管理

## 🏗️ 项目架构

```
你的项目/
├── browser/                    # 原始浏览器代码
│   ├── global_browser.py       # 本地Playwright浏览器
│   └── browser_extension/      # 浏览器扩展
├── external_api/               # 外部API集成
│   ├── twitter_source.py       # Twitter API
│   ├── booking_source.py       # 预订API
│   └── ...                     # 其他数据源
├── main_app.py                 # ✅ Browserless.io版本 (新增)
├── web_app.py                  # ✅ Web API服务 (新增)
├── Dockerfile                  # ✅ 容器配置 (新增)
├── requirements.txt            # ✅ 依赖管理 (新增)
└── .env.template              # ✅ 环境变量模板 (新增)
```

## 🌐 部署选项

### 选项1: Railway (推荐) ⭐

**优势**: 简单、部署快、支持WebSocket、自动扩容

**步骤**:
1. 访问 [railway.app](https://railway.app)
2. 使用GitHub登录
3. 点击"New Project" → "Deploy from GitHub repo"
4. 选择你的仓库
5. 设置环境变量:
   ```
   BROWSERLESS_TOKEN=你的API Token
   ENVIRONMENT=production
   ```
6. 等待部署完成

**成本**: 免费计划足够使用

---

### 选项2: Render 🌟

**优势**: 简单配置、免费计划、GitHub集成

**步骤**:
1. 访问 [render.com](https://render.com)
2. 连接GitHub账户
3. 创建新的"Web Service"
4. 选择你的仓库
5. 配置:
   - **构建命令**: `pip install -r requirements.txt`
   - **启动命令**: `uvicorn web_app:app --host 0.0.0.0 --port $PORT`
   - **环境变量**: 添加 `BROWSERLESS_TOKEN`
6. 点击"Create Web Service"

**成本**: 免费计划可用

---

### 选项3: AWS EC2 🏢

**优势**: 完全控制、高性能、可扩展

**步骤**:
1. 启动EC2实例 (Ubuntu 22.04)
2. 安装Docker:
   ```bash
   sudo apt update
   sudo apt install docker.io
   sudo usermod -aG docker ubuntu
   ```
3. 上传代码到实例:
   ```bash
   scp -r ./project/ ubuntu@your-ip:/home/ubuntu/
   ```
4. 构建和运行:
   ```bash
   cd /home/ubuntu/project
   docker build -t browser-automation .
   docker run -d -p 8000:8000 --env-file .env browser-automation
   ```
5. 配置安全组开放8000端口

**成本**: 按使用量计费 (约$3-10/月)

---

### 选项4: Google Cloud Run ☁️

**优势**: 无服务器、自动扩容、按使用付费

**步骤**:
1. 安装gcloud CLI
2. 认证:
   ```bash
   gcloud auth login
   ```
3. 构建和部署:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT-ID/browser-automation
   gcloud run deploy --image gcr.io/PROJECT-ID/browser-automation --platform managed
   ```
4. 设置环境变量

**成本**: 首次使用免费，然后按请求计费

## 🔧 本地测试

在部署前，你可以本地测试:

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 复制环境变量
cp .env.template .env
# 编辑 .env 文件，填入你的BROWSERLESS_TOKEN

# 3. 测试核心功能
python main_app.py

# 4. 测试Web API
python web_app.py
# 访问 http://localhost:8000 查看API文档
```

## 📡 API使用示例

部署成功后，你可以这样使用API:

### 导航到网页
```bash
curl -X POST "https://your-app.railway.app/api/browser/navigate" \\
  -H "Content-Type: application/json" \\
  -d '{
    "url": "https://www.baidu.com",
    "selectors": {"title": "title"},
    "wait_time": 2
  }'
```

### 批量任务
```bash
curl -X POST "https://your-app.railway.app/api/browser/batch" \\
  -H "Content-Type: application/json" \\
  -d '{
    "tasks": [
      {"url": "https://www.baidu.com", "wait_time": 2},
      {"url": "https://github.com", "wait_time": 2}
    ],
    "parallel": true
  }'
```

## 🔒 安全注意事项

1. **API Token保护**: 不要将BROWSERLESS_TOKEN提交到GitHub
2. **CORS配置**: 生产环境中限制允许的域名
3. **HTTPS**: 确保使用HTTPS协议
4. **限流**: 考虑添加API限流功能

## 📊 监控和维护

### 健康检查
- 访问 `/health` 端点检查服务状态
- 监控 `/api/status` 端点获取系统信息

### 日志监控
- Railway/Render提供内置日志查看
- AWS可以使用CloudWatch
- 设置告警通知

### 性能优化
- 调整并发连接数
- 优化页面加载时间
- 监控Browserless.io使用量

## 🚨 故障排除

### 常见问题

1. **连接失败**
   - 检查BROWSERLESS_TOKEN是否正确
   - 确认网络连接
   - 查看日志获取详细错误

2. **页面加载超时**
   - 增加wait_time参数
   - 检查目标网站是否可访问
   - 考虑添加重试机制

3. **内存使用过高**
   - 定期关闭浏览器连接
   - 限制并发任务数量
   - 优化代码逻辑

## 💡 下一步建议

1. **集成你现有的外部API**:
   - 修改`main_app.py`来调用你的Twitter、Booking等API
   - 创建组合任务，同时使用浏览器和API

2. **添加用户认证**:
   - 实现JWT或API Key认证
   - 为不同用户设置不同的配额

3. **扩展功能**:
   - 添加文件上传下载
   - 实现截图功能
   - 支持更多浏览器操作

4. **监控和告警**:
   - 集成Prometheus监控
   - 设置错误率告警
   - 监控API使用成本

## 🆘 需要帮助？

如果你在部署过程中遇到任何问题，可以：

1. 查看平台特定的文档
2. 检查服务日志
3. 确认所有环境变量已正确设置
4. 测试单个API端点

现在你的项目已经完全准备好部署了！选择一个平台开始吧！🎉