# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 启动方式

```bash
streamlit run app.py          # Web Dashboard（主力）
python main.py                # 命令行版本（全部患者）
python main.py --today        # 命令行版本（仅今日）
python main.py --feedback     # 命令行版本（录入反馈）
```

Windows 用户双击 `启动系统.bat` 一键启动。

## 架构

三层架构 + Event Bus：

```
app.py + pages/              ← UI 层（Streamlit）
    ↓
services/*.py                ← 业务逻辑层
    ↓
repositories/*.py            ← 数据访问层（纯 SQL，禁止放业务逻辑）
    ↓
repositories/base.py         ← 连接管理（get_connection / fetch_all / fetch_one / execute）
```

### 关键设计决策

- **复诊 ≠ 回访**：`visit_records` 表管理到院复诊，`followups` 表管理微信回访，两个独立系统。
- **事件总线**：所有跨模块事件通过 `core/event_bus.py` 的 `emit_event()` 发布，禁止 service 直接调 `timeline_repo.insert()`。未来扩展微信通知/审计日志只需 `subscribe()` 注册回调。
- **知识库按需加载**：`services/knowledge_service.py` 根据 `patient["treatment"]` 动态加载对应 `knowledge/*.txt`，不再全量传入 AI prompt。
- **差异化回访规则**：`followup_rules` 表按治疗项目控制回访间隔，规则耗尽自动标记患者完成。`services/followup_service.py` 的 `save_followup()` 是唯一入口。
- **风险与画像独立**：`risk_level` 是即时风险评级（标签+反馈驱动），`patient_profiles` 是五维长画像（疼痛/焦虑/配合/风格/复诊意愿），两者不互相依赖。

### 数据库

SQLite，文件 `data/clinic.db`，7 张表：`patients` / `followups` / `followup_rules` / `visit_records` / `risk_history` / `timeline_events` / `patient_profiles`。`db.py` 的 `init_db()` 负责建表和增量迁移（`ALTER TABLE ADD COLUMN`），首次运行自动初始化。

### AI 调用

- DeepSeek Chat API，通过 `openai` SDK（`base_url="https://api.deepseek.com"`）
- API Key 读取优先级：环境变量 `DEEPSEEK_API_KEY` → `api_key.txt`
- 话术生成：`services/ai_service.py`，temperature=0.7，max_tokens=500，自动注入患者画像上下文
- 摘要生成：`services/summary_service.py`，temperature=0.5，max_tokens=400，结果写入 `patients.ai_summary`

### 重要约定

- **不要在 service 中直接操作数据库连接**：所有 SQL 必须通过 `repositories/*.py` 的封装函数，参数和返回值使用普通字典。
- **修改 patients 表字段后**：必须更新 `init_db()` 中的 CREATE TABLE 和 ALTER TABLE 迁移逻辑，保证新旧数据库都能升级。
- **新增页面**：放在 `pages/` 目录，文件名格式 `N_中文名称.py`，Streamlit 自动识别为侧栏导航。
- **提示词独立存放**：`prompts/system_prompt.txt` 可随意编辑，改话术风格不用改代码。

### 开发规则

1. 禁止在 UI 中写 SQL
2. 禁止在 component 中写业务逻辑
3. service 不允许 import streamlit
4. repository 只负责数据访问
5. UI 必须保持统一 Design System（所有卡片统一圆角/阴影/padding）
6. 所有风险颜色统一使用 `ui/chart_theme.py` 的 COLORS
7. 所有 Plotly 图表使用 `ui/chart_theme.py` 的 `apply_theme()`
8. 优先小步重构，不允许一次性大改
