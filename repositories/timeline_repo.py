"""时间轴事件数据访问层。"""
from repositories.base import fetch_all, execute


def insert(patient_id, event_type, title, content=""):
    execute(
        "INSERT INTO timeline_events (patient_id, event_type, title, content) VALUES (?, ?, ?, ?)",
        (patient_id, event_type, title, content)
    )


def get_by_patient(patient_id, limit=30):
    return fetch_all(
        "SELECT * FROM timeline_events WHERE patient_id = ? ORDER BY created_at DESC LIMIT ?",
        (patient_id, limit)
    )
