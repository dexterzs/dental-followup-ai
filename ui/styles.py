"""
牙科术后回访系统 — 全局 CSS Design System
医疗 SaaS 风格 · 低饱和 · 清晰留白 · 不花哨
"""
import streamlit as st


def load_global_styles():
    """在 app.py / pages 开头调用一次，注入全局样式"""
    st.markdown(f"""
    <style>
    /* ============================================================
       CSS 变量（色调来自 .streamlit/config.toml）
       ============================================================ */
    :root {{
        --primary:   #2b6cb0;
        --primary-soft: #e8f0fb;
        --success:   #2b7a3e;
        --success-soft: #edf7ee;
        --warning:   #b86e00;
        --warning-soft: #fef7e6;
        --danger:    #c72a2a;
        --danger-soft:  #fef0f0;
        --text:      #262626;
        --text-muted:#6b6b6b;
        --text-light:#8c8c8c;
        --border:    #e8e8e8;
        --border-light: #f0f0f0;
        --bg-page:   #f5f6f8;
        --bg-card:   #ffffff;
        --bg-hover:  #f8fafb;
        --radius-sm: 6px;
        --radius-md: 10px;
        --radius-lg: 14px;
        --shadow-xs: 0 1px 2px rgba(0,0,0,0.04);
        --shadow-sm: 0 1px 3px rgba(0,0,0,0.06);
        --shadow-md: 0 2px 8px rgba(0,0,0,0.06);
    }}

    /* ============================================================
       1. 全局基础
       ============================================================ */
    .stApp {{
        background: var(--bg-page);
    }}
    .stApp * {{
        font-family: "PingFang SC", "Microsoft YaHei", "Helvetica Neue", sans-serif;
    }}

    /* 隐藏 Streamlit 默认元素（降低视觉噪音） */
    footer           {{ visibility: hidden; }}
    #MainMenu        {{ visibility: hidden; }}
    .stDeployButton  {{ display: none; }}
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* ============================================================
       2. 侧边栏
       ============================================================ */
    section[data-testid="stSidebar"] {{
        background: var(--bg-card);
        border-right: 1px solid var(--border);
    }}
    section[data-testid="stSidebar"] .st-emotion-cache-1cypcdb {{
        background: var(--bg-card);
    }}

    /* ============================================================
       3. Section Title（模块标题）
       ============================================================ */
    .section-title {{
        font-size: 15px;
        font-weight: 600;
        color: var(--text);
        margin-bottom: 14px;
        padding-bottom: 0;
        letter-spacing: 0.3px;
    }}

    /* ============================================================
       4. 统计卡片 card
       ============================================================ */
    .stat-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 20px 24px;
        box-shadow: var(--shadow-xs);
        transition: box-shadow 0.2s ease, border-color 0.2s ease;
    }}
    .stat-card:hover {{
        box-shadow: var(--shadow-sm);
        border-color: var(--border);
    }}
    .stat-label {{
        font-size: 12.5px;
        color: var(--text-muted);
        margin-bottom: 6px;
        letter-spacing: 0.2px;
    }}
    .stat-value {{
        font-size: 30px;
        font-weight: 700;
        color: var(--text);
        line-height: 1.2;
    }}

    /* ============================================================
       5. 通用内容卡片
       ============================================================ */
    .content-card {{
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 16px 20px;
        margin-bottom: 8px;
        box-shadow: var(--shadow-xs);
    }}

    /* ============================================================
       6. 风险 Badge
       ============================================================ */
    .risk-badge {{
        display: inline-block;
        padding: 2px 10px;
        border-radius: var(--radius-sm);
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.3px;
    }}
    .risk-high   {{ background: var(--danger-soft);  color: var(--danger); }}
    .risk-medium {{ background: var(--warning-soft); color: var(--warning); }}
    .risk-low    {{ background: var(--success-soft); color: var(--success); }}

    /* 状态 Badge */
    .status-badge {{
        display: inline-block;
        padding: 2px 10px;
        border-radius: var(--radius-sm);
        font-size: 12px;
        font-weight: 500;
    }}
    .status-active   {{ background: var(--primary-soft); color: var(--primary); }}
    .status-done     {{ background: var(--success-soft); color: var(--success); }}
    .status-lost     {{ background: var(--danger-soft);  color: var(--danger); }}

    /* ============================================================
       7. Button 微调
       ============================================================ */
    .stButton > button {{
        border-radius: var(--radius-sm) !important;
        font-weight: 500 !important;
        transition: all 0.15s ease !important;
        border: 1px solid var(--border) !important;
    }}
    .stButton > button:hover {{
        box-shadow: var(--shadow-sm);
    }}
    /* primary 按钮保持 config.toml 设定的 primaryColor */
    button[kind="primary"] {{
        box-shadow: var(--shadow-xs);
    }}

    /* ============================================================
       8. Tabs
       ============================================================ */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        border-bottom: 1px solid var(--border-light);
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: var(--radius-sm) var(--radius-sm) 0 0;
        padding: 8px 20px;
        font-size: 14px;
        font-weight: 500;
        color: var(--text-muted);
        background: transparent;
        border: none;
    }}
    .stTabs [aria-selected="true"] {{
        color: var(--primary);
        background: var(--primary-soft);
        border-bottom: 2px solid var(--primary);
    }}

    /* ============================================================
       9. Metric（Streamlit 内置 st.metric）
       ============================================================ */
    div[data-testid="stMetric"] {{
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-md);
        padding: 16px 20px;
        box-shadow: var(--shadow-xs);
    }}
    div[data-testid="stMetric"] label {{
        font-size: 12.5px !important;
        color: var(--text-muted) !important;
    }}
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {{
        font-size: 28px !important;
        font-weight: 700 !important;
        color: var(--text) !important;
    }}

    /* ============================================================
       10. Timeline 时间轴
       ============================================================ */
    .timeline-dot {{
        width: 10px;
        height: 10px;
        border-radius: 50%;
        flex-shrink: 0;
        margin-top: 5px;
    }}
    .timeline-line {{
        width: 2px;
        background: var(--border);
        flex: 1;
        min-height: 12px;
        margin: 0 auto;
    }}
    .timeline-item {{
        display: flex;
        margin-bottom: 12px;
        gap: 0;
    }}
    .timeline-col-dot {{
        width: 22px;
        text-align: center;
        flex-shrink: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
    }}
    .timeline-col-content {{
        flex: 1;
        margin-left: 10px;
        background: var(--bg-card);
        border: 1px solid var(--border-light);
        border-radius: var(--radius-sm);
        padding: 10px 14px;
    }}
    .timeline-time {{
        font-size: 11.5px;
        color: var(--text-light);
        margin-bottom: 3px;
    }}
    .timeline-title {{
        font-size: 13.5px;
        font-weight: 600;
        margin-bottom: 2px;
    }}
    .timeline-body {{
        font-size: 12.5px;
        color: var(--text-muted);
        line-height: 1.5;
    }}

    /* ============================================================
       11. Expander / 折叠面板
       ============================================================ */
    .stExpander {{
        border: 1px solid var(--border-light) !important;
        border-radius: var(--radius-sm) !important;
    }}

    /* ============================================================
       12. DataFrame 表格
       ============================================================ */
    [data-testid="stDataFrame"] {{
        border: 1px solid var(--border-light);
        border-radius: var(--radius-sm);
    }}
    [data-testid="stDataFrame"] th {{
        background: var(--bg-page) !important;
        font-weight: 600 !important;
        font-size: 12.5px !important;
        color: var(--text-muted) !important;
        text-transform: none !important;
    }}
    [data-testid="stDataFrame"] td {{
        font-size: 13.5px !important;
        color: var(--text) !important;
        border-bottom: 1px solid var(--border-light) !important;
    }}

    /* ============================================================
       13. Input / Select 表单
       ============================================================ */
    .stTextInput input, .stSelectbox [data-baseweb="select"] {{
        border-radius: var(--radius-sm) !important;
        border-color: var(--border) !important;
    }}
    .stTextInput input:focus {{
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 2px var(--primary-soft) !important;
    }}

    /* ============================================================
       14. Divider
       ============================================================ */
    hr {{
        border-color: var(--border-light) !important;
        margin: 16px 0 !important;
    }}

    /* ============================================================
       15. 页面标题区
       ============================================================ */
    .page-header {{
        margin-bottom: 24px;
    }}
    .page-header h1 {{
        font-size: 22px;
        font-weight: 700;
        color: var(--text);
        margin: 0 0 4px 0;
        letter-spacing: 0.2px;
    }}
    .page-header p {{
        font-size: 13px;
        color: var(--text-light);
        margin: 0;
    }}
    </style>
    """, unsafe_allow_html=True)
