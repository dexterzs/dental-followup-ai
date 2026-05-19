"""风险等级数据访问层。"""
from repositories.base import fetch_all, fetch_one, execute


def get_risk_stats():
    rows = fetch_all(
        "SELECT risk_level, COUNT(*) as cnt FROM patients WHERE status = '在诊' GROUP BY risk_level"
    )
    result = {"高风险": 0, "中风险": 0, "低风险": 0}
    for r in rows:
        result[r["risk_level"]] = r["cnt"]
    return result


def get_high_risk_patients():
    return fetch_all(
        "SELECT * FROM patients WHERE risk_level = '高风险' AND status = '在诊' ORDER BY next_followup"
    )


def get_history(patient_id):
    return fetch_all(
        "SELECT * FROM risk_history WHERE patient_id = ? ORDER BY created_at DESC",
        (patient_id,)
    )


def get_current_level(patient_id):
    row = fetch_one("SELECT risk_level FROM patients WHERE id = ?", (patient_id,))
    return row["risk_level"] if row else "低风险"


def update_level(patient_id, new_level):
    execute("UPDATE patients SET risk_level = ? WHERE id = ?", (new_level, patient_id))


def insert_history(patient_id, old_level, new_level, reason):
    execute(
        "INSERT INTO risk_history (patient_id, old_level, new_level, reason) VALUES (?, ?, ?, ?)",
        (patient_id, old_level, new_level, reason)
    )
