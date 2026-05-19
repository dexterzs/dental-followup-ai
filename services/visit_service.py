"""复诊业务逻辑层。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories import visit_repo
from core.event_bus import emit_event


def get_today_visits():
    return visit_repo.get_today()


def create_visit(patient_id, treatment, visit_date, note=""):
    return visit_repo.insert(patient_id, treatment, visit_date, note)


def complete_visit(visit_id, note=""):
    visit_repo.complete(visit_id, note)

    v = visit_repo.get_visit_detail(visit_id)
    if v:
        content = f"项目：{v['treatment']}" + (f"，备注：{note}" if note else "")
        emit_event(v['patient_id'], "到院复诊", f"复诊完成 · {v['name']}", content)


def cancel_visit(visit_id, note=""):
    visit_repo.cancel(visit_id, note)


def get_visit_history(patient_id):
    return visit_repo.get_history(patient_id)


def get_today_stats():
    return visit_repo.get_today_stats()
