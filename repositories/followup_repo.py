"""回访数据访问层：只负责 SQL。"""
from repositories.base import fetch_all, fetch_one, execute, get_connection
from datetime import datetime


# ---- 今日患者 ----

def get_today_patients():
    """今日需要微信回访的患者"""
    today = datetime.now().strftime("%Y-%m-%d")
    return fetch_all(
        "SELECT * FROM patients WHERE next_followup = ? AND status = '在诊' ORDER BY id",
        (today,)
    )


# ---- 回访记录 ----

def insert_followup(patient_id, message):
    """写入一条回访记录，返回新 ID"""
    return execute(
        "INSERT INTO followups (patient_id, message) VALUES (?, ?)",
        (patient_id, message)
    )


def update_followup_count(patient_id, followup_count, next_followup=None, status=None):
    """更新患者回访计数和下次日期"""
    if status:
        execute(
            "UPDATE patients SET followup_count = ?, next_followup = NULL, status = ? WHERE id = ?",
            (followup_count, status, patient_id)
        )
    else:
        execute(
            "UPDATE patients SET followup_count = ?, next_followup = ? WHERE id = ?",
            (followup_count, next_followup, patient_id)
        )


def get_patient_name(patient_id):
    row = fetch_one("SELECT name FROM patients WHERE id = ?", (patient_id,))
    return row["name"] if row else ""


def update_feedback(followup_id, feedback_text):
    execute(
        "UPDATE followups SET feedback = ? WHERE id = ?",
        (feedback_text, followup_id)
    )


def get_followup_patient_id(followup_id):
    row = fetch_one("SELECT patient_id FROM followups WHERE id = ?", (followup_id,))
    return row["patient_id"] if row else None


# ---- 历史查询 ----

def get_history(keyword="", page=1, page_size=20):
    """回访历史，JOIN 患者姓名，分页"""
    conditions = []
    params = []
    if keyword:
        conditions.append("p.name LIKE ?")
        params.append(f"%{keyword}%")

    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    conn = get_connection()
    total = conn.execute(
        f"SELECT COUNT(*) FROM followups f JOIN patients p ON f.patient_id = p.id {where}",
        params
    ).fetchone()[0]

    offset = (page - 1) * page_size
    rows = conn.execute(
        f"""SELECT f.id, f.message, f.feedback, f.created_at,
                   p.name, p.treatment, p.id as patient_id
            FROM followups f JOIN patients p ON f.patient_id = p.id
            {where} ORDER BY f.created_at DESC LIMIT ? OFFSET ?""",
        params + [page_size, offset]
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows], total


# ---- 规则查询 ----

def get_rules_by_treatment(treatment):
    return fetch_all(
        "SELECT * FROM followup_rules WHERE treatment = ? ORDER BY followup_stage",
        (treatment,)
    )


def get_all_rules():
    return fetch_all(
        "SELECT * FROM followup_rules ORDER BY treatment, followup_stage"
    )


def update_rule(rule_id, interval_days):
    execute("UPDATE followup_rules SET interval_days = ? WHERE id = ?", (interval_days, rule_id))


def add_rule(treatment, followup_stage, interval_days):
    execute(
        "INSERT INTO followup_rules (treatment, followup_stage, interval_days) VALUES (?, ?, ?)",
        (treatment, followup_stage, interval_days)
    )


def delete_rule(rule_id):
    execute("DELETE FROM followup_rules WHERE id = ?", (rule_id,))


def get_next_interval(treatment, current_stage):
    """查下一阶段回访间隔"""
    return fetch_one(
        "SELECT followup_stage, interval_days FROM followup_rules WHERE treatment = ? AND followup_stage = ?",
        (treatment, current_stage + 1)
    )
