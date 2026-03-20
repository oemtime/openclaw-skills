#!/bin/bash
# SMTP 邮件发送脚本 - 使用 Resend API

# 检查环境变量
if [ -z "$RESEND_API_KEY" ]; then
    echo "❌ 错误: 未设置 RESEND_API_KEY 环境变量"
    echo "请先设置: export RESEND_API_KEY='re_xxxxxx'"
    exit 1
fi

# 默认发件人
FROM_EMAIL="${FROM_EMAIL:-onboarding@resend.dev}"

# 解析参数
TO_EMAIL=""
SUBJECT=""
CONTENT=""
CONTENT_TYPE="text/plain"

while [[ $# -gt 0 ]]; do
    case $1 in
        --to)
            TO_EMAIL="$2"
            shift 2
            ;;
        --subject)
            SUBJECT="$2"
            shift 2
            ;;
        --html)
            CONTENT="$2"
            CONTENT_TYPE="text/html"
            shift 2
            ;;
        --text)
            CONTENT="$2"
            CONTENT_TYPE="text/plain"
            shift 2
            ;;
        --file)
            CONTENT=$(cat "$2")
            shift 2
            ;;
        *)
            echo "未知参数: $1"
            exit 1
            ;;
    esac
done

# 验证必填参数
if [ -z "$TO_EMAIL" ] || [ -z "$SUBJECT" ] || [ -z "$CONTENT" ]; then
    echo "用法: $0 --to <email> --subject <主题> [--text <内容>|--html <内容>|--file <文件>]"
    exit 1
fi

# 发送邮件
RESPONSE=$(curl -s -X POST 'https://api.resend.com/emails' \
    -H "Authorization: Bearer $RESEND_API_KEY" \
    -H 'Content-Type: application/json' \
    -d "{
        \"from\": \"$FROM_EMAIL\",
        \"to\": [\"$TO_EMAIL\"],
        \"subject\": \"$SUBJECT\",
        \"$(if [ "$CONTENT_TYPE" = "text/html" ]; then echo "html"; else echo "text"; fi)\": $(echo "$CONTENT" | jq -Rs .)
    }")

# 检查响应
if echo "$RESPONSE" | jq -e '.id' > /dev/null 2>&1; then
    echo "✅ 邮件发送成功"
    echo "📧 邮件ID: $(echo "$RESPONSE" | jq -r '.id')"
else
    echo "❌ 发送失败"
    echo "$RESPONSE" | jq '.'
    exit 1
fi
