import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_DIR = os.path.join(BASE_DIR, "knowledge")

# 治疗项目 → 知识文件映射
TREATMENT_FILES = {
    "拔牙":    "extraction.txt",
    "根管":    "root_canal.txt",
    "种植":    "implant.txt",
    "修复":    "repair.txt",
    "树脂充填": "filling.txt",
}


def _read_file(filename):
    """读取 knowledge/ 下的文件"""
    path = os.path.join(KNOWLEDGE_DIR, filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def load_knowledge_by_treatment(treatment):
    """
    根据治疗项目加载对应知识。
    总是附带 communication_rules.txt。
    如果项目文件不存在，回退到 medical_knowledge.txt。
    """
    filename = TREATMENT_FILES.get(treatment)

    if filename:
        content = _read_file(filename)
        if content:
            # 成功 → 拼上沟通策略
            communication = _read_file("communication_rules.txt")
            return content + "\n\n" + communication

    # 回退：加载旧版全量文件
    fallback = _read_file("medical_knowledge.txt")
    if fallback:
        return fallback

    # 最后兜底
    return "暂无该治疗项目的护理知识。"
