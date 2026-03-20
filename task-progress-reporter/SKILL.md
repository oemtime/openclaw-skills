---
name: task-progress-reporter
description: Task progress tracking and periodic reporting system. Use when executing long-running tasks that require periodic progress updates, checkpoint persistence, and guaranteed feedback to the user.
---

# Task Progress Reporter

强制性的任务进度汇报系统，解决"承诺汇报但石沉大海"的问题。

## 核心机制

### 1. 进度实时写入
```python
# 每完成一个任务单元立即写入
write_progress(task_id, current, total, status)
```

### 2. 定时汇报触发
```bash
# 每N个单位汇报一次
# 或每X分钟汇报一次
# 使用OpenClaw cron强制执行
```

### 3. 状态持久化
```
memory/progress/{task_id}.json  # 任务状态
memory/progress/{task_id}.log   # 进度日志
```

## 使用方法

### 方式1：按数量汇报（适合批量任务）
```python
from task_progress import ProgressReporter

reporter = ProgressReporter(
    task_name="1001skills",
    total=1001,
    report_every=100,  # 每100个汇报
    report_to="feishu"  # 强制发送到飞书
)

for i, item in enumerate(items):
    process(item)
    reporter.increment()  # 自动触发汇报
```

### 方式2：按时间汇报（适合长时间任务）
```python
reporter = ProgressReporter(
    task_name="data-processing",
    total=None,  # 未知总量
    report_interval_minutes=10  # 每10分钟汇报
)
```

### 方式3：混合汇报
```python
reporter = ProgressReporter(
    report_every=100,      # 每100个
    report_interval_minutes=30  # 或每30分钟（先到为准）
)
```

## 强制汇报机制

### 为什么不会忘？
1. **脚本级强制执行** - 不是口头承诺，是代码强制
2. **文件级状态** - 进度写入磁盘，崩溃也能恢复
3. **Cron级触发** - OpenClaw定时任务，到点就触发
4. **飞书级推送** - 直接调用message工具，不经过"我记不记得"

## 汇报格式

```
📊 任务进度汇报
━━━━━━━━━━━━━━━━━━━━
任务: 1001skills图卡生成
进度: 350/1001 (35%)
状态: ✅ 正常运行
已用: 45分钟
预计: 剩余85分钟
最近: 刚完成skill-0350
━━━━━━━━━━━━━━━━━━━━
```

## 故障恢复

如果任务中断：
```python
# 自动从checkpoint恢复
reporter = ProgressReporter.resume("1001skills")
# 从断点继续
```

## 使用场景

- ✅ 批量生成任务（每N个汇报）
- ✅ 长时间运行任务（每X分钟汇报）
- ✅ 多阶段任务（每阶段汇报）
- ✅ 需要用户确认的任务（阻塞等待反馈）
