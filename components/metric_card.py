"""统计指标卡片 — 纯展示，无业务逻辑"""
import streamlit as st


def render(label, value, unit="", color="#262626", delta=None):
    """独立指标卡片。delta 为 (text, color) 元组。"""
    delta_html = ""
    if delta:
        delta_html = f'<div style="font-size:12px;color:{delta[1]};margin-top:2px;">{delta[0]}</div>'

    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">{label}</div>
        <div class="stat-value" style="color:{color}">
            {value}<span style="font-size:14px;color:#8c8c8c;font-weight:400"> {unit}</span>
        </div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)
