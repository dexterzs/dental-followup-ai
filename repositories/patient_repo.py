"""患者数据访问层：只负责 SQL，不做业务逻辑。"""
from repositories.base import fetch_all, fetch_one, execute, execute_many, get_connection
from datetime import datetime, timedelta


# ---- 基础 CRUD ----

def get_all(status="在诊"):
    return fetch_all(
        "SELECT * FROM patients WHERE status = ? ORDER BY next_followup, id",
        (status,)
    )


def get_by_id(patient_id):
    return fetch_one(
        "SELECT * FROM patients WHERE id = ?", (patient_id,)
    )


def search(keyword="", status="全部", page=1, page_size=20):
    """搜索患者，返回 (列表, 总数)"""
    conditions = []
    params = []
    if keyword:
        conditions.append("(name LIKE ? OR treatment LIKE ?)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    if status and status != "全部":
        conditions.append("status = ?")
        params.append(status)

    where = "WHERE " + " AND ".join(conditions) if conditions else ""

    conn = get_connection()
    total = conn.execute(f"SELECT COUNT(*) FROM patients {where}", params).fetchone()[0]
    offset = (page - 1) * page_size
    rows = conn.execute(
        f"SELECT * FROM patients {where} ORDER BY next_followup, id LIMIT ? OFFSET ?",
        params + [page_size, offset]
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows], total


def insert(name, treatment, days_post_op, label="", next_followup=None, next_visit=None):
    today = datetime.now().strftime("%Y-%m-%d")
    return execute(
        """INSERT INTO patients (name, treatment, days_post_op, label, status, next_followup, next_visit)
           VALUES (?, ?, ?, ?, '在诊', ?, ?)""",
        (name, treatment, days_post_op, label, next_followup or today, next_visit)
    )


def update(patient_id, **kwargs):
    allowed = ["name", "treatment", "days_post_op", "label", "status", "next_followup", "next_visit"]
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return
    set_clause = ", ".join(f"{k} = ?" for k in updates)
    values = list(updates.values()) + [patient_id]
    execute(f"UPDATE patients SET {set_clause} WHERE id = ?", values)


def delete(patient_id):
    """删除患者及关联回访记录"""
    execute("DELETE FROM followups WHERE patient_id = ?", (patient_id,))
    execute("DELETE FROM patients WHERE id = ?", (patient_id,))


def update_field(patient_id, field, value):
    """更新单个字段"""
    execute(f"UPDATE patients SET {field} = ? WHERE id = ?", (value, patient_id))


# ---- 统计查询 ----

def get_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

    conn = get_connection()
    today_visit = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE next_visit = ? AND status = '在诊'", (today,)
    ).fetchone()[0]
    today_followup = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE next_followup = ? AND status = '在诊'", (today,)
    ).fetchone()[0]
    active = conn.execute("SELECT COUNT(*) FROM patients WHERE status = '在诊'").fetchone()[0]
    done = conn.execute("SELECT COUNT(*) FROM patients WHERE status = '完成'").fetchone()[0]
    total_fups = conn.execute("SELECT COUNT(*) FROM followups").fetchone()[0]
    recent_new = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE created_at >= ?", (week_ago,)
    ).fetchone()[0]
    conn.close()

    return {
        "today_visit_count": today_visit,
        "today_followup_count": today_followup,
        "active_count": active,
        "done_count": done,
        "total_followups": total_fups,
        "recent_new": recent_new,
    }


def get_label_distribution():
    return fetch_all(
        "SELECT label, COUNT(*) as cnt FROM patients WHERE label != '' GROUP BY label"
    )


def get_followup_trend(days=14):
    start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    return fetch_all(
        """SELECT DATE(created_at) as day, COUNT(*) as cnt
           FROM followups WHERE created_at >= ? GROUP BY day ORDER BY day""",
        (start,)
    )


def get_detail(patient_id):
    """获取患者详情 + 回访记录"""
    patient = get_by_id(patient_id)
    if not patient:
        return None
    followups = fetch_all(
        "SELECT * FROM followups WHERE patient_id = ? ORDER BY created_at DESC",
        (patient_id,)
    )
    return {"patient": patient, "followups": followups}
