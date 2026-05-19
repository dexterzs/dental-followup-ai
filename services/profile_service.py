import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_connection, upsert_patient_profile, get_patient_profile


def analyze_profile(patient_id):
    """
    分析患者画像，计算五个维度的评分。
    返回 dict 或 None。
    """
    conn = get_connection()
    patient = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    if not patient:
        conn.close()
        return None

    followups = conn.execute(
        "SELECT * FROM followups WHERE patient_id = ? ORDER BY created_at", (patient_id,)
    ).fetchall()
    conn.close()

    label = patient["label"] or ""

    # ---- 1. 疼痛敏感度 ----
    pain_score = 50
    if "怕疼" in label:
        pain_score += 25
    pain_kw = ["疼", "痛", "难受", "不舒服"]
    pain_count = sum(1 for f in followups if f["feedback"] and any(kw in f["feedback"] for kw in pain_kw))
    pain_score += min(pain_count * 8, 25)
    pain_score = max(0, min(100, pain_score))

    # ---- 2. 焦虑等级 ----
    anxiety_score = 50
    if "高焦虑" in label:
        anxiety_score += 30
    elif "怕疼" in label:
        anxiety_score += 10
    anxiety_kw = ["担心", "怕", "紧张", "焦虑", "睡不着"]
    anxiety_count = sum(1 for f in followups if f["feedback"] and any(kw in f["feedback"] for kw in anxiety_kw))
    anxiety_score += min(anxiety_count * 8, 20)
    anxiety_score = max(0, min(100, anxiety_score))

    # ---- 3. 配合度 ----
    compliance_score = 50
    if "不爱复诊" in label:
        compliance_score -= 25
    total_fups = len(followups)
    replied_fups = sum(1 for f in followups if f["feedback"])
    if total_fups > 0:
        reply_rate = replied_fups / total_fups
        if reply_rate >= 0.8:
            compliance_score += 20
        elif reply_rate >= 0.5:
            compliance_score += 5
        elif reply_rate < 0.3:
            compliance_score -= 20
    compliance_score = max(0, min(100, compliance_score))

    # ---- 4. 沟通风格 ----
    if anxiety_score >= 70:
        style = "安抚型"
    elif compliance_score <= 35:
        style = "鼓励型"
    elif total_fups >= 3 and replied_fups <= 1:
        style = "简洁型"
    else:
        style = "标准"

    # ---- 5. 复诊意愿 ----
    revisit_score = compliance_score  # 基础 = 配合度
    if patient["status"] == "失访":
        revisit_score -= 30
    if "不爱复诊" in label:
        revisit_score -= 15
    visit_count = conn_followup_visits(patient_id)
    if visit_count >= 2:
        revisit_score += 10
    revisit_score = max(0, min(100, revisit_score))

    # 写入数据库
    upsert_patient_profile(patient_id,
        pain_sensitive=pain_score,
        anxiety_level=anxiety_score,
        compliance_level=compliance_score,
        communication_style=style,
        revisit_probability=revisit_score,
    )

    return get_patient_profile(patient_id)


def conn_followup_visits(patient_id):
    """统计已完成的到院复诊次数"""
    conn = get_connection()
    cnt = conn.execute(
        "SELECT COUNT(*) FROM visit_records WHERE patient_id = ? AND status = '已完成'",
        (patient_id,)
    ).fetchone()[0]
    conn.close()
    return cnt


def get_or_create_profile(patient_id):
    """获取画像，不存在则自动分析生成"""
    profile = get_patient_profile(patient_id)
    if not profile:
        profile = analyze_profile(patient_id)
    return profile


def get_profile_context(patient_id):
    """
    获取画像的文字摘要，供 AI 使用。
    返回用于拼入 prompt 的简短文本。
    """
    profile = get_or_create_profile(patient_id)
    if not profile:
        return ""

    style_hints = {
        "安抚型": "该患者焦虑程度较高，请使用更温和安抚的语气，多给予心理支持",
        "鼓励型": "该患者配合度较低，请强调复诊的重要性，语气要鼓励但不催促",
        "简洁型": "该患者回复较少，请保持话术简短精炼，直接说明要点",
        "标准": "请使用标准的口吻进行沟通",
    }

    hint = style_hints.get(profile["communication_style"], "")
    return f"""
患者画像：
- 疼痛敏感度：{profile['pain_sensitive']}/100
- 焦虑等级：{profile['anxiety_level']}/100
- 配合度：{profile['compliance_level']}/100
- 复诊意愿：{profile['revisit_probability']}/100
- 沟通风格：{profile['communication_style']}
{hint}
""".strip()
