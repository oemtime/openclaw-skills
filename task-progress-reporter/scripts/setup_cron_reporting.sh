#!/bin/bash
# 定时汇报设置脚本
# 解决"每N个汇报"和"每X分钟汇报"的强制触发问题

TASK_NAME="${1:-default-task}"
REPORT_EVERY="${2:-100}"
INTERVAL_MIN="${3:-10}"

echo "设置定时汇报: $TASK_NAME"
echo "每 $REPORT_EVERY 个任务单元汇报一次"
echo "或每 $INTERVAL_MIN 分钟汇报一次"

# 创建定时任务（使用OpenClaw cron）
openclaw cron add "${TASK_NAME}-progress-report" \
    --schedule "*/${INTERVAL_MIN} * * * *" \
    --command "python3 ~/.openclaw/workspace/skills/task-progress-reporter/scripts/progress_reporter.py $TASK_NAME" \
    --target main

echo "✅ 定时汇报已设置"
echo "任务ID: ${TASK_NAME}-progress-report"
echo "查看: openclaw cron list"
