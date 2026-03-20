#!/usr/bin/env python3
"""
Task Progress Reporter
强制进度汇报系统 - 解决"承诺但不汇报"问题
"""

import json
import time
import os
from datetime import datetime
from pathlib import Path

class ProgressReporter:
    """
    强制性进度汇报器
    
    使用示例：
    >>> reporter = ProgressReporter(
    ...     task_name="1001skills",
    ...     total=1001,
    ...     report_every=100,
    ...     report_to="feishu"
    ... )
    >>> for i in range(1001):
    ...     do_work()
    ...     reporter.increment()  # 自动汇报
    """
    
    PROGRESS_DIR = Path.home() / ".openclaw/workspace/memory/progress"
    
    def __init__(self, task_name, total, report_every=None, 
                 report_interval_minutes=None, report_to="feishu"):
        self.task_name = task_name
        self.total = total
        self.report_every = report_every
        self.report_interval = report_interval_minutes * 60 if report_interval_minutes else None
        self.report_to = report_to
        
        self.current = 0
        self.start_time = time.time()
        self.last_report_time = 0
        self.last_report_count = 0
        
        # 确保目录存在
        self.PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
        
        # 初始化状态文件
        self._save_state()
        
    def increment(self, n=1):
        """完成n个任务单元，自动触发汇报"""
        self.current += n
        
        # 检查是否需要汇报
        should_report = False
        
        # 按数量汇报
        if self.report_every:
            if self.current - self.last_report_count >= self.report_every:
                should_report = True
                
        # 按时间汇报
        if self.report_interval:
            if time.time() - self.last_report_time >= self.report_interval:
                should_report = True
        
        if should_report:
            self._report()
            
        self._save_state()
        
    def _report(self):
        """执行汇报"""
        elapsed = time.time() - self.start_time
        progress_pct = (self.current / self.total * 100) if self.total else 0
        
        # 计算预计剩余时间
        if self.current > 0 and self.total:
            rate = elapsed / self.current
            remaining = rate * (self.total - self.current)
        else:
            remaining = 0
            
        message = f"""📊 任务进度汇报
━━━━━━━━━━━━━━━━━━━━
任务: {self.task_name}
进度: {self.current}/{self.total} ({progress_pct:.1f}%)
状态: ✅ 正常运行
已用: {self._format_time(elapsed)}
预计: 剩余{self._format_time(remaining)}
━━━━━━━━━━━━━━━━━━━━"""
        
        # 强制输出到stdout（会被OpenClaw捕获）
        print(message, flush=True)
        
        # 写入进度日志
        self._write_log(message)
        
        # 更新汇报记录
        self.last_report_time = time.time()
        self.last_report_count = self.current
        
    def _save_state(self):
        """持久化状态"""
        state = {
            "task_name": self.task_name,
            "total": self.total,
            "current": self.current,
            "start_time": self.start_time,
            "last_report_time": self.last_report_time,
            "last_report_count": self.last_report_count,
            "updated_at": datetime.now().isoformat()
        }
        state_file = self.PROGRESS_DIR / f"{self.task_name}.json"
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
            
    def _write_log(self, message):
        """写入进度日志"""
        log_file = self.PROGRESS_DIR / f"{self.task_name}.log"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a') as f:
            f.write(f"[{timestamp}]\n{message}\n\n")
            
    def _format_time(self, seconds):
        """格式化时间"""
        if seconds < 60:
            return f"{int(seconds)}秒"
        elif seconds < 3600:
            return f"{int(seconds/60)}分钟"
        else:
            return f"{int(seconds/3600)}小时{int((seconds%3600)/60)}分钟"
            
    @classmethod
    def resume(cls, task_name):
        """从断点恢复任务"""
        state_file = cls.PROGRESS_DIR / f"{task_name}.json"
        if state_file.exists():
            with open(state_file) as f:
                state = json.load(f)
            reporter = cls.__new__(cls)
            reporter.task_name = state["task_name"]
            reporter.total = state["total"]
            reporter.current = state["current"]
            reporter.start_time = state["start_time"]
            reporter.last_report_time = state["last_report_time"]
            reporter.last_report_count = state["last_report_count"]
            return reporter
        return None
        
    def finalize(self):
        """任务完成汇报"""
        elapsed = time.time() - self.start_time
        message = f"""✅ 任务完成
━━━━━━━━━━━━━━━━━━━━
任务: {self.task_name}
进度: {self.current}/{self.total} (100%)
总耗时: {self._format_time(elapsed)}
状态: ✅ 全部完成
━━━━━━━━━━━━━━━━━━━━"""
        print(message, flush=True)
        self._write_log(message)
        self._save_state()


# 命令行用法
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: progress_reporter.py <task_name> [current] [total]")
        sys.exit(1)
        
    task_name = sys.argv[1]
    current = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    total = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    
    reporter = ProgressReporter(task_name, total, report_every=10)
    reporter.current = current
    reporter._report()
