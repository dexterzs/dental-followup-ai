"""风险分析业务逻辑层。"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repositories.patient_repo import get_by_id
from repositories.risk_repo import (
    get_current_level, update_level, insert_history, get_risk_stats, get_high_risk_patients
)
from core.event_bus import emit_event
from repositories.base import fetch_all


def analyze_risk(patient_id):
    """分析患者风险等级并写入数据库。返回 (new_level, reason)"""
    patient = get_by_id(patient_id)
    if not patient:
        return None, None

    followups = fetch_all(
        "SELECT * FROM followups WHERE patient_id = ? ORDER BY created_at", (patient_id,)
    )
    label = patient["label"] or ""
    feedbacks = [f["feedback"] for f in followups if f["feedback"]]
    no_reply_count = sum(1 for f in followups if not f["feedback"])

    score = 0
    reasons = []

    if "高焦虑" in label:
        score += 30; reasons.append("高焦虑标签")
    if "怕疼" in label:
        score += 15; reasons.append("怕疼标签")

    pain_kw = ["疼", "痛", "难受", "不舒服", "肿", "出血"]
    pain_count = sum(1 for fb in feedbacks for kw in pain_kw if kw in fb)
    if pain_count >= 3:
        score += 25; reasons.append(f"多次疼痛反馈({pain_count}次)")
    elif pain_count >= 1:
        score += 10; reasons.append("偶有不适反馈")

    if no_reply_count >= 2:
        score += 20; reasons.append(f"连续{no_reply_count}次未回复")
    if "不爱复诊" in label and no_reply_count >= 1:
        score += 20; reasons.append("不爱复诊且未回复")
    if patient["treatment"] == "种植":
        score += 5

    if score >= 30:
        new_level = "高风险"
    elif score >= 15:
        new_level = "中风险"
    else:
        new_level = "低风险"

    reason = "；".join(reasons) if reasons else "各项指标正常"

    old_level = get_current_level(patient_id)
    if old_level != new_level:
        update_level(patient_id, new_level)
        insert_history(patient_id, old_level, new_level, reason)
        emit_event(patient_id, "风险升级", f"风险变更 · {patient['name']}",
                        f"{old_level} → {new_level}，原因：{reason}")

    return new_level, reason


def analyze_all_patients():
    changed = 0
    for p in fetch_all("SELECT id FROM patients WHERE status = '在诊'"):
        level, _ = analyze_risk(p["id"])
        if level:
            changed += 1
    return changed


def get_risk_summary():
    stats = get_risk_stats()
    high_list = get_high_risk_patients()
    return {
        "low": stats["低风险"], "mid": stats["中风险"], "high": stats["高风险"],
        "high_list": high_list,
    }
