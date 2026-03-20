# SMTP Sender Skill

邮件发送服务 - 使用 Resend API

## 功能

- 发送纯文本邮件
- 发送 HTML 邮件
- 从文件读取内容发送

## 安装要求

1. curl (已预装)
2. jq (用于 JSON 处理)
3. Resend API Key

### 安装 jq

```bash
brew install jq
```

## 配置

设置环境变量：

```bash
export RESEND_API_KEY="re_xxxxxxxx"  # 从 resend.com 获取
export FROM_EMAIL="noreply@yourdomain.com"  # 可选，默认 onboarding@resend.dev
```

添加到 ~/.zshrc 使其永久生效：

```bash
echo 'export RESEND_API_KEY="your-api-key"' >> ~/.zshrc
```

## 使用方法

### 发送纯文本邮件

```bash
./send-email.sh --to "user@example.com" --subject "测试邮件" --text "这是邮件内容"
```

### 发送 HTML 邮件

```bash
./send-email.sh --to "user@example.com" --subject "测试邮件" --html "<h1>标题</h1><p>内容</p>"
```

### 从文件发送

```bash
./send-email.sh --to "user@example.com" --subject "报告" --file ./report.txt
```

## 获取 Resend API Key

1. 访问 https://resend.com
2. 注册/登录账号
3. 进入 API Keys 页面
4. 创建新的 API Key
5. 复制并保存（只显示一次）

## 免费额度

- 每天 3000 封邮件
- 足够个人使用和小型项目
