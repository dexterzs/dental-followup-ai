"""回访业务逻辑层。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from repositories import followup_repo
from core.event_bus import emit_event


def get_today_patients():
    return followup_repo.get_today_patients()


def get_history(keyword="", page=1, page_size=20):
    return followup_repo.get_history(keyword, page, page_size)


def save_followup(patient_id, message):
    """保存回访记录，根据规则自动计算下次日期；规则耗尽则标记完成"""
    # 写入回访
    followup_repo.insert_followup(patient_id, message)

    # 时间轴
    name = followup_repo.get_patient_name(patient_id)
    emit_event(patient_id, "微信回访", f"微信回访 · {name}", message[:200])

    # 查规则
    from repositories.patient_repo import get_by_id
    patient = get_by_id(patient_id)
    new_count = patient["followup_count"] + 1
    rule = followup_repo.get_next_interval(patient["treatment"], new_count)

    if rule:
        next_date = (datetime.now() + timedelta(days=rule["interval_days"])).strftime("%Y-%m-%d")
        followup_repo.update_followup_count(patient_id, new_count, next_followup=next_date)
    else:
        followup_repo.update_followup_count(patient_id, new_count, status="完成")

    # 规则耗尽也写事件
    if not rule:
        emit_event(patient_id, "系统备注", f"治疗完成 · {name}", "回访规则已全部完成")


def save_feedback(followup_id, feedback_text, new_status=None):
    """保存患者反馈"""
    followup_repo.update_feedback(followup_id, feedback_text)

    pid = followup_repo.get_followup_patient_id(followup_id)
    if pid:
        name = followup_repo.get_patient_name(pid)
        emit_event(pid, "患者反馈", f"患者回复 · {name}", feedback_text[:200])

        if new_status == "失访":
            emit_event(pid, "失访", f"患者失访 · {name}", "患者被标记为失访")
            from repositories.patient_repo import update_field
            update_field(pid, "status", "失访")
        elif new_status:
            from repositories.patient_repo import update_field
            update_field(pid, "status", new_status)
