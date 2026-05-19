import os
import sys
from datetime import datetime, timedelta
from openai import OpenAI

from db import get_all_patients, get_today_patients, get_today_followups, update_feedback, get_connection, get_next_interval

# Windows 终端默认用 GBK，强制用 UTF-8 避免编码报错
sys.stdout.reconfigure(encoding="utf-8")

# ============================================================
# 1. 配置
# ============================================================
API_KEY = os.getenv("DEEPSEEK_API_KEY")
if not API_KEY:
    key_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "api_key.txt")
    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as f:
            API_KEY = f.read().strip()

if not API_KEY:
    print("错误：未找到 DeepSeek API Key")
    print("请任选一种方式设置：")
    print("  方式1: 在项目目录下创建 api_key.txt，将密钥粘贴进去")
    print("  方式2: 设置环境变量 export DEEPSEEK_API_KEY='你的key'")
    exit(1)

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ============================================================
# 2. 读取外部文件
# ============================================================
def load_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"错误：文件不存在 → {path}")
        exit(1)


# ============================================================
# 3. 数据库操作
# ============================================================
def save_followup(patient_id, message):
    """保存回访记录，根据规则自动计算下次回访日期；规则耗尽则标记完成"""
    conn = get_connection()

    # 查患者当前信息
    patient = conn.execute(
        "SELECT treatment, followup_count FROM patients WHERE id = ?",
        (patient_id,)
    ).fetchone()

    # 写入回访记录
    conn.execute(
        "INSERT INTO followups (patient_id, message) VALUES (?, ?)",
        (patient_id, message)
    )

    # 新回访次数
    new_count = patient["followup_count"] + 1

    # 查规则表
    rule = get_next_interval(patient["treatment"], new_count)

    if rule:
        next_date = (datetime.now() + timedelta(days=rule["interval_days"])).strftime("%Y-%m-%d")
        conn.execute(
            "UPDATE patients SET followup_count = ?, next_followup = ? WHERE id = ?",
            (new_count, next_date, patient_id)
        )
    else:
        conn.execute(
            "UPDATE patients SET followup_count = ?, next_followup = NULL, status = '完成' WHERE id = ?",
            (new_count, patient_id)
        )

    conn.commit()
    conn.close()


# ============================================================
# 4. 调用 DeepSeek 生成回访话术
# ============================================================
def generate_message(patient, system_prompt, knowledge):
    """根据患者信息生成回访话术（patient 是字典，字段名和数据库一致）"""
    user_prompt = f"""请根据以下患者信息生成回访话术：

患者姓名：{patient['name']}
治疗项目：{patient['treatment']}
术后天数：第{patient['days_post_op']}天
患者标签：{patient['label']}

以下是相关医疗知识供参考：
{knowledge}
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        max_tokens=500,
    )

    return response.choices[0].message.content


# ============================================================
# 5. 反馈录入
# ============================================================
def feedback_mode():
    """交互式录入患者反馈"""
    print("=" * 50)
    print("  患者反馈录入")
    print("=" * 50)

    followups = get_today_followups()
    if not followups:
        print("\n今天还没有回访记录。")
        return

    # 筛选还没填反馈的
    pending = [f for f in followups if not f['feedback']]
    if not pending:
        print(f"\n今天 {len(followups)} 条回访已全部录入反馈。")
        return

    print(f"\n今天共 {len(followups)} 条回访，其中 {len(pending)} 条待录入反馈：\n")

    for f in pending:
        print(f"  [{pending.index(f)+1}] {f['name']} | {f['treatment']} | {f['created_at']}")
        # 显示话术前60字
        preview = f['message'].replace('\n', ' ')[:60]
        print(f"      话术: {preview}...")
        print()

    # 让用户选择要录入的患者
    choice = input(f"请选择要录入反馈的患者（1-{len(pending)}，输入 q 退出）: ").strip()
    if choice.lower() == 'q':
        return

    try:
        idx = int(choice) - 1
        if idx < 0 or idx >= len(pending):
            print("序号超出范围")
            return
    except ValueError:
        print("请输入有效数字")
        return

    target = pending[idx]
    print(f"\n正在为 {target['name']} 录入反馈...")
    print(f"完整话术：\n{target['message']}\n")

    feedback_text = input("请输入患者回复内容（直接回车表示无回复）: ").strip()

    # 询问是否需要改状态
    print("\n患者当前状态选项：")
    print("  1 - 保持不变（在诊）")
    print("  2 - 标记为'完成'（治疗结束）")
    print("  3 - 标记为'失访'（联系不上）")
    status_choice = input("请选择（1-3，默认1）: ").strip()

    status_map = {"2": "完成", "3": "失访"}
    new_status = status_map.get(status_choice)

    update_feedback(target['id'], feedback_text, new_status)

    status_msg = f"，状态→{new_status}" if new_status else ""
    print(f"\n✓ 反馈已保存{status_msg}")


# ============================================================
# 6. 主流程
# ============================================================
def main():
    # 反馈模式不需要调用 API
    if "--feedback" in sys.argv:
        feedback_mode()
        return

    # 判断是否只处理今日患者
    today_only = "--today" in sys.argv

    print("=" * 50)
    title = "  牙科术后回访生成器"
    if today_only:
        title += "（今日回访）"
    print(title)
    print("=" * 50)

    # 加载提示词和知识库
    system_prompt = load_file(os.path.join(BASE_DIR, "prompts", "system_prompt.txt"))
    knowledge = load_file(os.path.join(BASE_DIR, "knowledge", "medical_knowledge.txt"))

    # 读取患者数据
    if today_only:
        patients = get_today_patients()
        if not patients:
            print("\n今天没有需要回访的患者。")
            return
    else:
        patients = get_all_patients()

    print(f"\n共读取到 {len(patients)} 位患者\n")

    # 输出文件
    output_path = os.path.join(BASE_DIR, "output", "result.txt")
    results = []

    for i, patient in enumerate(patients):
        pid = patient['id']
        name = patient['name']
        treatment = patient['treatment']
        days = patient['days_post_op']
        label = patient['label']

        print(f"[{i+1}/{len(patients)}] 正在为 {name} 生成回访话术...")
        print(f"    治疗: {treatment} | 术后第{days}天 | 标签: {label}")

        try:
            message = generate_message(patient, system_prompt, knowledge)

            # 保存到数据库
            save_followup(pid, message)

            # 组装文本记录
            record = f"{'─' * 40}\n患者：{name}\n治疗：{treatment}\n术后天数：第{days}天\n标签：{label}\n\n回访话术：\n{message}\n"
            results.append(record)
            print(f"    ✓ 完成（已保存到数据库）\n")
        except Exception as e:
            error_record = f"{'─' * 40}\n患者：{name}\n治疗：{treatment}\n错误：{str(e)}\n"
            results.append(error_record)
            print(f"    ✗ 出错：{e}\n")

    # 写入输出文件
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("牙科术后回访话术生成结果\n")
        f.write(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"模式：{'今日回访' if today_only else '全部患者'}\n")
        f.write("=" * 50 + "\n\n")
        f.write("\n".join(results))

    print(f"全部完成！结果已保存到：{output_path}")

    # 显示统计
    conn = get_connection()
    total_followups = conn.execute("SELECT COUNT(*) FROM followups").fetchone()[0]
    conn.close()
    print(f"数据库累计回访记录：{total_followups} 条")


if __name__ == "__main__":
    main()
