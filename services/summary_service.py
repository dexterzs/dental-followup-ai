import os
import sys
from datetime import datetime
from openai import OpenAI

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import get_connection
from core.event_bus import emit_event

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _get_client():
    """初始化 DeepSeek 客户端"""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        key_file = os.path.join(BASE_DIR, "api_key.txt")
        if os.path.exists(key_file):
            with open(key_file, "r", encoding="utf-8") as f:
                api_key = f.read().strip()
    if not api_key:
        raise RuntimeError("未找到 API Key")
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com", timeout=60.0)


def generate_summary(patient_id):
    """
    为指定患者生成 AI 摘要。
    返回摘要文字，同时写入数据库。
    """
    conn = get_connection()

    # 1. 读取患者信息
    patient = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    if not patient:
        conn.close()
        return None

    # 2. 读取所有回访记录
    followups = conn.execute(
        "SELECT * FROM followups WHERE patient_id = ? ORDER BY created_at",
        (patient_id,)
    ).fetchall()
    conn.close()

    # 3. 构建回访时间线文本
    timeline_parts = []
    for f in followups:
        msg_preview = f["message"][:80].replace("\n", " ")
        fb = f["feedback"] if f["feedback"] else "（暂无回复）"
        timeline_parts.append(
            f"[{f['created_at']}] 话术：{msg_preview}... | 患者回复：{fb}"
        )
    timeline_text = "\n".join(timeline_parts) if timeline_parts else "（暂无回访记录）"

    # 4. 组装 Prompt
    system_prompt = """你是一位资深口腔科医生助理，负责为医生总结患者情况。
请根据患者资料和回访记录，生成一份简洁的患者摘要。

要求：
1. 包含三个部分：当前恢复情况、潜在风险判断、沟通建议
2. 使用临床、专业的语言，但保持医生之间沟通的自然语气
3. 控制字数在 200 字以内
4. 不要编造信息，只基于提供的资料
5. 纯文本输出，不使用任何格式标记"""

    user_prompt = f"""请为该患者生成摘要：

【基本信息】
姓名：{patient['name']}
治疗项目：{patient['treatment']}
术后天数：第{patient['days_post_op']}天
患者标签：{patient['label'] or '无'}
状态：{patient['status']}
已回访次数：{patient['followup_count']}次

【回访时间线】
{timeline_text}"""

    # 5. 调用 AI
    client = _get_client()
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.5,
            max_tokens=400,
        )
        summary = response.choices[0].message.content
    except Exception as e:
        summary = f"摘要生成失败: {e}\n\n请稍后重试。如果持续失败，检查网络或 API Key。"

    # 6. 保存到数据库
    conn2 = get_connection()
    conn2.execute(
        "UPDATE patients SET ai_summary = ? WHERE id = ?",
        (summary, patient_id)
    )
    conn2.commit()
    conn2.close()

    # 写入时间轴（仅成功时）
    if not summary.startswith("摘要生成失败"):
        name = patient["name"]
        insert_timeline_event(patient_id, "AI摘要", f"AI 摘要更新 · {name}", summary[:200])

    return summary


def get_summary(patient_id):
    """读取已保存的摘要（不调用 AI）"""
    conn = get_connection()
    row = conn.execute(
        "SELECT ai_summary FROM patients WHERE id = ?", (patient_id,)
    ).fetchone()
    conn.close()
    if row and row["ai_summary"]:
        return row["ai_summary"]
    return None
