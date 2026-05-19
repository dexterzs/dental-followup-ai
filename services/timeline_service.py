"""时间轴业务逻辑层。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories.timeline_repo import insert, get_by_patient


def create_event(patient_id, event_type, title, content=""):
    insert(patient_id, event_type, title, content)


def get_timeline(patient_id, limit=30):
    return get_by_patient(patient_id, limit)
