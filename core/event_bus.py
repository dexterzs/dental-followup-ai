"""
事件总线：统一的事件发布中心。

所有 service 通过 emit_event() 发布事件，
内部统一写入 timeline_events，并支持未来扩展。

扩展方式：
    from core.event_bus import subscribe
    subscribe(lambda event: send_wechat(event))
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories.timeline_repo import insert as insert_timeline

# 订阅者列表：每个订阅者是一个 callable，接收 event dict
_subscribers = []


def subscribe(callback):
    """注册事件订阅者。callback 接收 event dict。"""
    _subscribers.append(callback)


def emit_event(patient_id, event_type, title, content="", metadata=None):
    """
    发布事件。
    1. 写入 timeline_events 表
    2. 通知所有订阅者
    """
    # 写入数据库
    insert_timeline(patient_id, event_type, title, content)

    # 通知订阅者（未来扩展点：websocket / 微信 / 审计日志）
    event = {
        "patient_id": patient_id,
        "event_type": event_type,
        "title": title,
        "content": content,
        "metadata": metadata or {},
    }
    for callback in _subscribers:
        try:
            callback(event)
        except Exception:
            pass  # 订阅者异常不影响主流程
