import os
from openai import OpenAI

from services.knowledge_service import load_knowledge_by_treatment
from services.profile_service import get_profile_context

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _get_client():
    """初始化 DeepSeek 客户端（内部使用）"""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        key_file = os.path.join(BASE_DIR, "api_key.txt")
        if os.path.exists(key_file):
            with open(key_file, "r", encoding="utf-8") as f:
                api_key = f.read().strip()
    if not api_key:
        raise RuntimeError("未找到 API Key，请设置 api_key.txt 或环境变量")
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com", timeout=60.0)


def _load_prompt(filename):
    """加载提示词文件（prompts/ 目录）"""
    path = os.path.join(BASE_DIR, "prompts", filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def generate_message(patient):
    """
    根据患者信息生成回访话术。
    patient 字典需要包含: name, treatment, days_post_op, label
    根据 treatment 自动加载对应知识文件，减少 token 消耗。
    返回生成的文字。
    """
    client = _get_client()
    system_prompt = _load_prompt("system_prompt.txt")
    knowledge = load_knowledge_by_treatment(patient["treatment"])

    # 读取患者画像上下文
    profile_context = ""
    pid = patient.get("id")
    if pid:
        profile_context = get_profile_context(pid)

    user_prompt = f"""请根据以下患者信息生成回访话术：

患者姓名：{patient['name']}
治疗项目：{patient['treatment']}
术后天数：第{patient['days_post_op']}天
患者标签：{patient['label']}

{profile_context}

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
