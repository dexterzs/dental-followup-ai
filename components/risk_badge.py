"""风险等级 Badge — 纯展示"""
import streamlit as st

CLASS_MAP = {"高风险": "risk-high", "中风险": "risk-medium", "低风险": "risk-low"}


def render(level):
    """渲染风险等级徽章。level: 高风险 / 中风险 / 低风险"""
    css_class = CLASS_MAP.get(level, "risk-low")
    st.markdown(f'<span class="risk-badge {css_class}">{level}</span>', unsafe_allow_html=True)


def render_inline(level):
    """同 render，无换行，适合嵌入其他元素"""
    css_class = CLASS_MAP.get(level, "risk-low")
    return f'<span class="risk-badge {css_class}">{level}</span>'
