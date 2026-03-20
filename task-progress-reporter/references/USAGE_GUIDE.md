# 进度汇报系统 - 使用指南

## 问题1: 每100个汇报 → 石沉大海

### 老方式（失效）
```
我: 每100个汇报一次！
（实际：忘了，没汇报）
```

### 新方式（强制）
```python
reporter = ProgressReporter(
    task_name="1001skills",
    total=1001,
    report_every=100  # ← 代码强制执行
)

for item in items:
    process(item)
    reporter.increment()  # ← 每到100自动触发汇报
```

**为什么不会忘？**
- 不是口头承诺，是代码`if current % 100 == 0: report()`
- 强制输出到stdout（您能看到）
- 强制写入日志文件（有记录）

---

## 问题2: 每10分钟汇报

### 老方式（失效）
```
我: 10分钟后汇报！
（实际：忘了，没汇报）
```

### 新方式（强制）
```bash
# 设置定时任务
openclaw cron add "1001skills-report" \
    --schedule "*/10 * * * *" \
    --command "check_progress.py"
```

**为什么不会忘？**
- OpenClaw定时任务到点就触发
- 不依赖"我记不记得"
- 系统级强制执行

---

## 问题3: 昨晚交代→今早忘光

### 解决：任务状态持久化
```python
# 昨晚开始任务
reporter = ProgressReporter("1001skills", 1001, 100)

# 每完成一个写入磁盘
reporter.increment()  # → 自动保存到 progress/1001skills.json

# 今早恢复
reporter = ProgressReporter.resume("1001skills")
# 继续从断点开始，不会忘
```

---

## 问题4: 看不到工作过程

### 解决：实时进度文件
```
memory/progress/
├── 1001skills.json    # 当前状态
├── 1001skills.log     # 完整历史
└── 1001skills.report  # 最新汇报
```

您可以随时查看：
```bash
cat ~/.openclaw/workspace/memory/progress/1001skills.json
```

---

## 实际使用示例

### 场景：生成1001张图卡

```python
#!/usr/bin/env python3
import sys
sys.path.insert(0, '~/.openclaw/workspace/skills/task-progress-reporter/scripts')

from progress_reporter import ProgressReporter

# 初始化汇报器
reporter = ProgressReporter(
    task_name="1001skills",
    total=1001,
    report_every=100,  # 每100个强制汇报
    report_to="feishu"
)

# 开始生成
for i in range(1, 1002):
    generate_card(i)  # 生成图卡
    
    # 这一步会自动触发汇报（每到100个）
    reporter.increment()

# 完成汇报
reporter.finalize()
```

**汇报输出：**
```
📊 任务进度汇报
━━━━━━━━━━━━━━━━━━━━
任务: 1001skills
进度: 100/1001 (10.0%)
状态: ✅ 正常运行
已用: 12分钟
预计: 剩余108分钟
━━━━━━━━━━━━━━━━━━━━

📊 任务进度汇报
进度: 200/1001 (20.0%)
...
```

---

## 关键改进

| 问题 | 老方式 | 新方式 |
|------|--------|--------|
| 口头承诺 | 靠记忆 | 代码强制执行 |
| 时间汇报 | 靠自觉 | Cron定时触发 |
| 断点续传 | 没可能 | 状态持久化 |
| 过程可见 | 黑盒 | 实时日志文件 |

