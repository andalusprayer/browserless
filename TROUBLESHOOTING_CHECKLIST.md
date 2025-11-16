# Browserless.io 连接问题排查清单

## ✅ 立即检查项

### 1. Token有效性
- [ ] Token是否从 https://browserless.io 控制台获取
- [ ] Token格式是否正确（通常>30字符）
- [ ] 账户是否仍有余额
- [ ] 账户是否处于活动状态

### 2. 网络连接
- [ ] 能够访问 https://chrome.browserless.io
- [ ] 网络防火墙是否阻止WebSocket连接
- [ ] 代理服务器是否影响连接

### 3. API端点
- [ ] 使用正确的WebSocket协议
- [ ] 包含正确的token参数
- [ ] 使用正确的端点路径

## 🛠️ 修复步骤

### 步骤1：验证Token
```bash
# 检查token格式
echo $BROWSERLESS_TOKEN | wc -c
# 应该显示>30字符
```

### 步骤2：测试连接
```bash
# 运行诊断工具
python browserless_troubleshoot.py
```

### 步骤3：应用修复
```python
# 使用修复版客户端
from fixed_browserless_client import BrowserlessClient
client = BrowserlessClient()
browser = await client.get_browser()
```

## 💡 常见问题解答

**Q: 为什么得到502 Bad Gateway？**
A: 可能是API端点URL错误，应该使用WebSocket而不是HTTP

**Q: Token格式看起来正确但连接失败？**
A: 可能是账户余额不足或token权限问题

**Q: cloud.browserless.io vs chrome.browserless.io？**
A: chrome.browserless.io是主要端点，cloud.browserless.io是备用端点

**Q: 如何确认连接成功？**
A: 浏览器对象应该成功创建，能够执行简单任务如导航到网页

## 🎯 解决方案优先级

1. **立即解决**：使用修复版客户端
2. **深度诊断**：运行诊断工具  
3. **根本解决**：检查Browserless.io控制台
4. **备用方案**：如果服务有问题，考虑其他托管方案

## 📞 获取帮助

如果问题仍然存在：
1. 检查Browserless.io状态页面
2. 联系Browserless.io技术支持
3. 查看官方文档获取最新API端点