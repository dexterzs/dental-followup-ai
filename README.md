# 牙科术后智能回访系统 🦷

基于 DeepSeek AI 的牙科术后微信回访话术自动生成系统，已落地宝丰县中医院口腔科。

## 核心功能

- **AI 个性化话术生成**：根据患者治疗项目、术后天数、个人标签，自动生成适合微信发送的回访话术
- **五维患者画像分析**：疼痛敏感度、焦虑等级、配合度、沟通风格、复诊意愿，驱动个性化沟通策略
- **智能风险评估**：综合标签、反馈关键词、回复率等多维度量化评估患者风险等级
- **差异化回访调度**：不同治疗项目（拔牙/根管/种植/修复/树脂充填）有独立的回访时间规则
- **闭环反馈学习**：患者回复 → 画像更新 → 风险重评 → 下次生成更精准

## 支持的治疗项目

| 项目 | 回访节点 |
|------|----------|
| 拔牙 | 术后1天 → 3天 → 7天 |
| 根管治疗 | 术后2天 → 7天 → 30天 |
| 种植 | 术后1天 → 7天 → 90天 |
| 修复 | 术后1天 → 7天 → 30天 |
| 树脂充填 | 术后1天 → 7天 |

## 患者标签支持

- 怕疼 → 安抚性沟通，提前告知预期感受
- 高焦虑 → 情绪关怀优先，给予安全感
- 不爱复诊 → 温和强调复诊重要性，主动帮预约

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

任选一种方式：
- 在项目根目录创建 `api_key.txt`，写入 DeepSeek API Key
- 设置环境变量 `DEEPSEEK_API_KEY`

### 3. 初始化数据库

```bash
python db.py
```

### 4. 启动系统

```bash
# Web Dashboard（推荐）
streamlit run app.py

# 命令行 - 全部患者
python main.py

# 命令行 - 仅今日待回访
python main.py --today

# 命令行 - 录入患者反馈
python main.py --feedback
```

Windows 用户可直接双击 `启动系统.bat`。

## 技术架构

三层架构 + 事件总线：

```
app.py + pages/          ← UI 层 (Streamlit)
    ↓
services/*.py            ← 业务逻辑层
    ↓
repositories/*.py        ← 数据访问层 (纯 SQL)
    ↓
core/event_bus.py        ← 事件总线 (解耦跨模块通信)
```

- **AI 引擎**：DeepSeek Chat API
- **数据库**：SQLite
- **前端**：Streamlit + Plotly
- **架构原则**：UI 不写 SQL，Service 不 import Streamlit，Repository 只做数据访问

## 数据库表结构

| 表 | 说明 |
|----|------|
| patients | 患者主表（含风险等级、AI摘要、回访状态） |
| followups | 回访记录（AI话术 + 患者反馈） |
| followup_rules | 按治疗项目的差异化回访规则 |
| visit_records | 到院复诊记录 |
| risk_history | 风险等级变更历史 |
| timeline_events | 患者全生命周期事件时间轴 |
| patient_profiles | 五维患者画像 |

## 项目结构

```
dental-followup-ai/
├── app.py                  # Streamlit 主入口
├── main.py                 # 命令行入口
├── db.py                   # 数据库初始化 + 基础查询
├── 启动系统.bat             # Windows 一键启动
├── prompts/
│   └── system_prompt.txt   # AI 提示词（可独立编辑）
├── knowledge/              # 按治疗项目分文件的医疗知识库
│   ├── extraction.txt      # 拔牙护理知识
│   ├── root_canal.txt      # 根管护理知识
│   ├── implant.txt         # 种植护理知识
│   ├── repair.txt          # 修复护理知识
│   ├── filling.txt         # 树脂充填护理知识
│   └── communication_rules.txt  # 按标签的沟通策略
├── services/               # 业务逻辑层
│   ├── ai_service.py       # AI 话术生成
│   ├── summary_service.py  # AI 患者摘要
│   ├── followup_service.py # 回访调度
│   ├── risk_service.py     # 风险评估
│   ├── profile_service.py  # 患者画像
│   └── ...
├── repositories/           # 数据访问层
├── core/
│   └── event_bus.py        # 事件总线
├── ui/                     # UI 组件和主题
├── pages/                  # Streamlit 子页面
├── components/             # 可复用 UI 组件
└── data/
    └── clinic.db           # SQLite 数据库
```

## License

MIT
