#!/bin/bash
# API使用示例脚本

# 设置你的部署URL
DEPLOY_URL="https://your-app.railway.app"  # 替换为实际URL

echo "🔧 测试你的浏览器自动化API..."

echo ""
echo "1️⃣ 健康检查"
curl -s "$DEPLOY_URL/health" | python -m json.tool

echo ""
echo "2️⃣ 导航到百度"
curl -X POST "$DEPLOY_URL/api/browser/navigate" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.baidu.com", "wait_time": 2}' | python -m json.tool

echo ""
echo "3️⃣ 批量任务测试"
curl -X POST "$DEPLOY_URL/api/browser/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "tasks": [
      {"url": "https://httpbin.org/get", "wait_time": 2},
      {"url": "https://httpbin.org/html", "wait_time": 2}
    ],
    "parallel": true
  }' | python -m json.tool

echo ""
echo "✅ API测试完成！"
echo "📖 完整API文档: $DEPLOY_URL/docs"