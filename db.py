import sqlite3
import os
from datetime import datetime, timedelta

# 数据库文件路径（和脚本同目录）
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "clinic.db")


def get_connection():
    """获取数据库连接"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 让查询结果可以用字典方式访问
    return conn


def init_db():
    """初始化数据库：建表 + 插入示例数据"""
    conn = get_connection()
    cursor = conn.cursor()

    # ---- 建表 ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            treatment     TEXT    NOT NULL,   -- 治疗项目
            days_post_op  INTEGER NOT NULL,   -- 术后天数
            label         TEXT    DEFAULT '',  -- 患者标签
            status        TEXT    DEFAULT '在诊', -- 患者状态：在诊/完成/失访
            followup_count INTEGER DEFAULT 0,   -- 回访次数
            next_followup TEXT,                  -- 下次微信回访日期 (YYYY-MM-DD)
            next_visit    TEXT,                  -- 下次到院复诊日期 (YYYY-MM-DD)
            ai_summary    TEXT    DEFAULT '',    -- AI 患者摘要
            risk_level    TEXT    DEFAULT '低风险', -- 风险等级：低风险/中风险/高风险
            created_at    TEXT    DEFAULT (datetime('now','localtime'))
        )
    """)

    # 兼容旧数据库：如果 ai_summary 列不存在则添加
    try:
        cursor.execute("SELECT ai_summary FROM patients LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE patients ADD COLUMN ai_summary TEXT DEFAULT ''")

    # 兼容旧数据库：如果 risk_level 列不存在则添加
    try:
        cursor.execute("SELECT risk_level FROM patients LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE patients ADD COLUMN risk_level TEXT DEFAULT '低风险'")

    # 兼容旧数据库：如果 next_visit 列不存在则添加
    try:
        cursor.execute("SELECT next_visit FROM patients LIMIT 1")
    except sqlite3.OperationalError:
        cursor.execute("ALTER TABLE patients ADD COLUMN next_visit TEXT")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS followups (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id   INTEGER NOT NULL,
            message      TEXT    NOT NULL,    -- AI 生成的回访话术
            feedback     TEXT    DEFAULT '',  -- 患者反馈
            created_at   TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS followup_rules (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            treatment      TEXT    NOT NULL,   -- 治疗项目
            followup_stage INTEGER NOT NULL,   -- 第几次回访 (1, 2, 3...)
            interval_days  INTEGER NOT NULL    -- 术后第几天回访
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS risk_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL,
            old_level   TEXT    NOT NULL,
            new_level   TEXT    NOT NULL,
            reason      TEXT    NOT NULL,       -- 变化原因
            created_at  TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS visit_records (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL,
            treatment   TEXT    NOT NULL,       -- 本次复诊项目
            visit_date  TEXT    NOT NULL,       -- 复诊日期 (YYYY-MM-DD)
            status      TEXT    DEFAULT '待复诊', -- 待复诊/已完成/已取消
            note        TEXT    DEFAULT '',     -- 复诊备注
            created_at  TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timeline_events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id  INTEGER NOT NULL,
            event_type  TEXT    NOT NULL,       -- 初诊/微信回访/患者反馈/风险升级/到院复诊/AI摘要/系统备注/失访
            title       TEXT    NOT NULL,
            content     TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patient_profiles (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id           INTEGER NOT NULL UNIQUE,
            pain_sensitive       INTEGER DEFAULT 50,   -- 疼痛敏感度 0-100
            anxiety_level        INTEGER DEFAULT 50,   -- 焦虑等级 0-100
            compliance_level     INTEGER DEFAULT 50,   -- 配合度 0-100
            communication_style  TEXT    DEFAULT '标准', -- 标准/安抚型/鼓励型/简洁型
            revisit_probability  INTEGER DEFAULT 50,   -- 复诊意愿 0-100
            updated_at           TEXT    DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    # 一次性迁移：将 patients.next_visit 导入 visit_records
    cursor.execute("SELECT COUNT(*) FROM visit_records")
    if cursor.fetchone()[0] == 0:
        old = cursor.execute(
            "SELECT id, treatment, next_visit FROM patients WHERE next_visit IS NOT NULL AND next_visit != ''"
        ).fetchall()
        for r in old:
            cursor.execute(
                "INSERT INTO visit_records (patient_id, treatment, visit_date, status) VALUES (?, ?, ?, '待复诊')",
                (r["id"], r["treatment"], r["next_visit"])
            )
        if old:
            print(f"已从 patients.next_visit 迁移 {len(old)} 条复诊记录到 visit_records")

    # 一次性迁移：将历史数据导入 timeline_events
    cursor.execute("SELECT COUNT(*) FROM timeline_events")
    if cursor.fetchone()[0] == 0:
        migrated = 0

        # followups → 微信回访 + 患者反馈
        fups = cursor.execute(
            "SELECT f.*, p.name FROM followups f JOIN patients p ON f.patient_id = p.id ORDER BY f.created_at"
        ).fetchall()
        for f in fups:
            cursor.execute(
                "INSERT INTO timeline_events (patient_id, event_type, title, content, created_at) VALUES (?, '微信回访', ?, ?, ?)",
                (f["patient_id"], f"微信回访 · {f['name']}", f["message"][:200], f["created_at"])
            )
            if f["feedback"]:
                cursor.execute(
                    "INSERT INTO timeline_events (patient_id, event_type, title, content, created_at) VALUES (?, '患者反馈', ?, ?, ?)",
                    (f["patient_id"], f"患者回复 · {f['name']}", f["feedback"][:200], f["created_at"])
                )
            migrated += 1

        # risk_history → 风险升级
        risks = cursor.execute(
            "SELECT r.*, p.name FROM risk_history r JOIN patients p ON r.patient_id = p.id ORDER BY r.created_at"
        ).fetchall()
        for r in risks:
            cursor.execute(
                "INSERT INTO timeline_events (patient_id, event_type, title, content, created_at) VALUES (?, '风险升级', ?, ?, ?)",
                (r["patient_id"], f"风险变更 · {r['name']}",
                 f"{r['old_level']} → {r['new_level']}，原因：{r['reason']}", r["created_at"])
            )
            migrated += 1

        # visit_records → 到院复诊
        visits = cursor.execute(
            "SELECT v.*, p.name FROM visit_records v JOIN patients p ON v.patient_id = p.id ORDER BY v.created_at"
        ).fetchall()
        for v in visits:
            cursor.execute(
                "INSERT INTO timeline_events (patient_id, event_type, title, content, created_at) VALUES (?, '到院复诊', ?, ?, ?)",
                (v["patient_id"], f"复诊 · {v['name']} · {v['treatment']}",
                 f"状态：{v['status']}" + (f"，备注：{v['note']}" if v['note'] else ""), v["created_at"])
            )
            migrated += 1

        if migrated:
            print(f"已迁移 {migrated} 条事件到 timeline_events")

    # ---- 插入回访规则（仅当表为空时） ----
    cursor.execute("SELECT COUNT(*) FROM followup_rules")
    if cursor.fetchone()[0] == 0:
        rules = [
            # 拔牙：术后1天 → 3天 → 7天
            ("拔牙", 1, 1),
            ("拔牙", 2, 3),
            ("拔牙", 3, 7),
            # 根管：术后2天 → 7天 → 30天
            ("根管", 1, 2),
            ("根管", 2, 7),
            ("根管", 3, 30),
            # 种植：术后1天 → 7天 → 90天
            ("种植", 1, 1),
            ("种植", 2, 7),
            ("种植", 3, 90),
            # 修复：术后1天 → 7天 → 30天
            ("修复", 1, 1),
            ("修复", 2, 7),
            ("修复", 3, 30),
            # 树脂充填：术后1天 → 7天
            ("树脂充填", 1, 1),
            ("树脂充填", 2, 7),
        ]
        cursor.executemany(
            "INSERT INTO followup_rules (treatment, followup_stage, interval_days) VALUES (?, ?, ?)",
            rules
        )

    # ---- 插入示例数据（仅当表为空时） ----
    cursor.execute("SELECT COUNT(*) FROM patients")
    if cursor.fetchone()[0] == 0:
        today = datetime.now()
        sample_patients = [
            # (姓名, 治疗项目, 术后天数, 标签, 状态, 下次回访日期)
            ("张三", "拔牙",     1, "怕疼",     "在诊", today.strftime("%Y-%m-%d")),
            ("李四", "根管",     2, "高焦虑",   "在诊", today.strftime("%Y-%m-%d")),
            ("王五", "种植",     3, "不爱复诊", "在诊", today.strftime("%Y-%m-%d")),
            ("赵六", "修复",     1, "怕疼",     "在诊", today.strftime("%Y-%m-%d")),
            ("钱七", "树脂充填", 1, "高焦虑",   "在诊", today.strftime("%Y-%m-%d")),
            ("孙八", "拔牙",     3, "不爱复诊", "在诊", today.strftime("%Y-%m-%d")),
            ("周九", "根管",     1, "怕疼",     "在诊", today.strftime("%Y-%m-%d")),
            ("吴十", "种植",     7, "高焦虑",   "在诊", today.strftime("%Y-%m-%d")),
            # 加一个明天的，用来测试"今日回访筛选"
            ("郑十一", "拔牙",   1, "怕疼",     "在诊", (today + timedelta(days=1)).strftime("%Y-%m-%d")),
        ]
        cursor.executemany(
            "INSERT INTO patients (name, treatment, days_post_op, label, status, next_followup) VALUES (?, ?, ?, ?, ?, ?)",
            sample_patients
        )
        print(f"已插入 {len(sample_patients)} 条示例患者数据")

    conn.commit()
    conn.close()
    print("数据库初始化完成:", DB_PATH)


def get_all_patients(status="在诊"):
    """读取所有患者（默认只查'在诊'状态的）"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM patients WHERE status = ? ORDER BY next_followup, id",
        (status,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]  # 转成普通字典列表，和原来 CSV 行为一致


def get_today_patients():
    """筛选今天需要微信回访的患者（微信发消息）"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM patients WHERE next_followup = ? AND status = '在诊' ORDER BY id",
        (today,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_today_visit_patients():
    """筛选今天需要到院复诊的患者（来医院）"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM patients WHERE next_visit = ? AND status = '在诊' ORDER BY id",
        (today,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_today_followups():
    """读取今天生成的、还没有反馈的回访记录（带患者姓名）"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        """SELECT f.id, f.message, f.feedback, f.created_at,
                  p.name, p.treatment, p.label, p.id as patient_id
           FROM followups f
           JOIN patients p ON f.patient_id = p.id
           WHERE f.created_at LIKE ?
           ORDER BY f.id""",
        (today + "%",)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_feedback(followup_id, feedback, new_status=None):
    """更新回访反馈，可同时修改患者状态（如改为'完成'或'失访'）"""
    conn = get_connection()

    conn.execute(
        "UPDATE followups SET feedback = ? WHERE id = ?",
        (feedback, followup_id)
    )

    if new_status:
        # 找到这条回访对应的患者，更新其状态
        row = conn.execute(
            "SELECT patient_id FROM followups WHERE id = ?", (followup_id,)
        ).fetchone()
        if row:
            conn.execute(
                "UPDATE patients SET status = ? WHERE id = ?",
                (new_status, row["patient_id"])
            )

    conn.commit()
    conn.close()


def get_next_interval(treatment, current_stage):
    """
    查询下一次回访的间隔天数。
    current_stage: 当前回访次数（即 followup_count，回访前）
    返回: (stage, interval_days) 或 None（规则耗尽）
    例：拔牙第1次→返回(1,1)，第2次→(2,3)，第3次→(3,7)，第4次→None
    """
    next_stage = current_stage + 1
    conn = get_connection()
    row = conn.execute(
        "SELECT followup_stage, interval_days FROM followup_rules WHERE treatment = ? AND followup_stage = ?",
        (treatment, next_stage)
    ).fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_rules_by_treatment(treatment):
    """获取某个治疗项目的所有规则，按 stage 排序"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM followup_rules WHERE treatment = ? ORDER BY followup_stage",
        (treatment,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_rules():
    """获取全部规则，按治疗项目和 stage 排序"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM followup_rules ORDER BY treatment, followup_stage"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_rule(rule_id, interval_days):
    """更新某条规则的间隔天数"""
    conn = get_connection()
    conn.execute(
        "UPDATE followup_rules SET interval_days = ? WHERE id = ?",
        (interval_days, rule_id)
    )
    conn.commit()
    conn.close()


def add_rule(treatment, followup_stage, interval_days):
    """新增一条回访规则"""
    conn = get_connection()
    conn.execute(
        "INSERT INTO followup_rules (treatment, followup_stage, interval_days) VALUES (?, ?, ?)",
        (treatment, followup_stage, interval_days)
    )
    conn.commit()
    conn.close()


def delete_rule(rule_id):
    """删除一条回访规则"""
    conn = get_connection()
    conn.execute("DELETE FROM followup_rules WHERE id = ?", (rule_id,))
    conn.commit()
    conn.close()


def get_risk_stats():
    """获取各风险等级人数"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT risk_level, COUNT(*) as cnt FROM patients WHERE status = '在诊' GROUP BY risk_level"
    ).fetchall()
    conn.close()
    result = {"高风险": 0, "中风险": 0, "低风险": 0}
    for r in rows:
        result[r["risk_level"]] = r["cnt"]
    return result


def get_high_risk_patients():
    """获取高风险患者列表"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM patients WHERE risk_level = '高风险' AND status = '在诊' ORDER BY next_followup"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_risk_history(patient_id):
    """获取某患者风险等级变更历史"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM risk_history WHERE patient_id = ? ORDER BY created_at DESC",
        (patient_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_risk_level(patient_id, new_level, reason):
    """更新患者风险等级，同时记录变更历史"""
    conn = get_connection()

    # 查旧等级
    row = conn.execute(
        "SELECT risk_level FROM patients WHERE id = ?", (patient_id,)
    ).fetchone()
    old_level = row["risk_level"] if row else "低风险"

    if old_level == new_level:
        conn.close()
        return  # 没变化，不记录

    # 更新患者
    conn.execute(
        "UPDATE patients SET risk_level = ? WHERE id = ?",
        (new_level, patient_id)
    )
    # 记录历史
    conn.execute(
        "INSERT INTO risk_history (patient_id, old_level, new_level, reason) VALUES (?, ?, ?, ?)",
        (patient_id, old_level, new_level, reason)
    )
    # 写入时间轴
    name = conn.execute("SELECT name FROM patients WHERE id = ?", (patient_id,)).fetchone()["name"]
    conn.execute(
        "INSERT INTO timeline_events (patient_id, event_type, title, content) VALUES (?, '风险升级', ?, ?)",
        (patient_id, f"风险变更 · {name}", f"{old_level} → {new_level}，原因：{reason}")
    )

    conn.commit()
    conn.close()


def get_today_visits():
    """读取今天的所有复诊记录（带患者信息）"""
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    rows = conn.execute(
        """SELECT v.*, p.name, p.label, p.risk_level, p.days_post_op, p.status as patient_status
           FROM visit_records v
           JOIN patients p ON v.patient_id = p.id
           WHERE v.visit_date = ? AND p.status = '在诊'
           ORDER BY v.status, v.id""",
        (today,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_visit_history(patient_id):
    """获取某患者的所有复诊记录"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM visit_records WHERE patient_id = ? ORDER BY visit_date DESC, id DESC",
        (patient_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def insert_timeline_event(patient_id, event_type, title, content=""):
    """插入一条时间轴事件"""
    conn = get_connection()
    conn.execute(
        "INSERT INTO timeline_events (patient_id, event_type, title, content) VALUES (?, ?, ?, ?)",
        (patient_id, event_type, title, content)
    )
    conn.commit()
    conn.close()


def get_patient_timeline(patient_id, limit=30):
    """获取患者时间轴（按时间倒序）"""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM timeline_events WHERE patient_id = ? ORDER BY created_at DESC LIMIT ?",
        (patient_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_patient_profile(patient_id):
    """读取患者画像，不存在则返回 None"""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM patient_profiles WHERE patient_id = ?", (patient_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def upsert_patient_profile(patient_id, **kwargs):
    """创建或更新患者画像"""
    allowed = ["pain_sensitive", "anxiety_level", "compliance_level",
               "communication_style", "revisit_probability"]
    updates = {k: v for k, v in kwargs.items() if k in allowed}
    if not updates:
        return

    conn = get_connection()
    exists = conn.execute(
        "SELECT id FROM patient_profiles WHERE patient_id = ?", (patient_id,)
    ).fetchone()

    if exists:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [patient_id]
        conn.execute(
            f"UPDATE patient_profiles SET {set_clause}, updated_at = datetime('now','localtime') WHERE patient_id = ?",
            values
        )
    else:
        fields = ["patient_id"] + list(updates.keys())
        placeholders = ["?"] * len(fields)
        values = [patient_id] + list(updates.values())
        conn.execute(
            f"INSERT INTO patient_profiles ({', '.join(fields)}) VALUES ({', '.join(placeholders)})",
            values
        )

    conn.commit()
    conn.close()


# 如果直接运行这个文件，执行初始化
if __name__ == "__main__":
    init_db()
