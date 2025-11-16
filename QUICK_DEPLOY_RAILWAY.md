# 🚀 Railway 3分钟快速部署

## 前置条件
- GitHub账户
- 你的项目代码已推送到GitHub

## 部署步骤

### 1. 准备代码
```bash
# 确保以下文件存在:
# - main_app.py
# - web_app.py  
# - requirements.txt
# - Dockerfile
# - .env.template

# 推送到GitHub
git add .
git commit -m "添加Browserless.io部署配置"
git push origin main
```

### 2. 部署到Railway
1. 访问 [railway.app](https://railway.app)
2. 点击"Login" → "Login with GitHub"
3. 点击"New Project" → "Deploy from GitHub repo"
4. 选择你的仓库
5. Railway会自动检测并部署

### 3. 配置环境变量
在Railway项目设置中添加:
```
BROWSERLESS_TOKEN=2TQwG85POaQYUYqa352e91f57fb5592b9d83fb4463b32d31c
ENVIRONMENT=production
```

### 4. 获取访问地址
部署完成后，Railway会提供类似这样的URL:
`https://your-project-name.railway.app`

## 测试API

### 健康检查
```bash
curl https://your-project-name.railway.app/health
```

### 简单任务测试
```bash
curl -X POST "https://your-project-name.railway.app/api/browser/navigate" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.baidu.com",
    "wait_time": 2
  }'
```

## 🎉 完成！
你的浏览器自动化服务现在已经在线运行！

## 故障排除
- 如果部署失败，检查Build Logs
- 如果API返回错误，检查应用Logs
- 确认环境变量已正确设置