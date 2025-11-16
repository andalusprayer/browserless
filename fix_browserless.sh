#!/bin/bash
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
