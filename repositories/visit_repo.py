"""复诊记录数据访问层。"""
from repositories.base import fetch_all, fetch_one, execute, get_connection
from datetime import datetime


def get_today():
    """今日复诊列表（JOIN 患者信息）"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        """SELECT v.id as visit_id, v.treatment as visit_treatment,
                  v.visit_date, v.status as visit_status, v.note,
                  p.id as patient_id, p.name, p.label, p.risk_level,
                  p.days_post_op, p.status as patient_status, p.next_followup
           FROM visit_records v
           JOIN patients p ON v.patient_id = p.id
           WHERE v.visit_date = ? AND v.status != '已取消'
           ORDER BY v.status, v.id""",
        (today,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def insert(patient_id, treatment, visit_date, note=""):
    return execute(
        "INSERT INTO visit_records (patient_id, treatment, visit_date, note) VALUES (?, ?, ?, ?)",
        (patient_id, treatment, visit_date, note)
    )


def complete(visit_id, note=""):
    if note:
        execute("UPDATE visit_records SET status = '已完成', note = ? WHERE id = ?", (note, visit_id))
    else:
        execute("UPDATE visit_records SET status = '已完成' WHERE id = ?", (visit_id,))


def cancel(visit_id, note=""):
    if note:
        execute("UPDATE visit_records SET status = '已取消', note = ? WHERE id = ?", (note, visit_id))
    else:
        execute("UPDATE visit_records SET status = '已取消' WHERE id = ?", (visit_id,))


def get_history(patient_id):
    return fetch_all(
        "SELECT * FROM visit_records WHERE patient_id = ? ORDER BY visit_date DESC, id DESC",
        (patient_id,)
    )


def get_today_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    total = conn.execute(
        "SELECT COUNT(*) FROM visit_records WHERE visit_date = ? AND status != '已取消'", (today,)
    ).fetchone()[0]
    done = conn.execute(
        "SELECT COUNT(*) FROM visit_records WHERE visit_date = ? AND status = '已完成'", (today,)
    ).fetchone()[0]
    conn.close()
    return {"total": total, "done": done, "pending": total - done}


def get_visit_detail(visit_id):
    return fetch_one(
        """SELECT v.treatment, v.patient_id, p.name
           FROM visit_records v JOIN patients p ON v.patient_id = p.id WHERE v.id = ?""",
        (visit_id,)
    )
