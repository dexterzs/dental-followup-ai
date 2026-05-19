"""五维患者画像雷达图 — 纯展示"""
import streamlit as st
import plotly.graph_objects as go
from ui.chart_theme import apply_theme, new_radar, COLORS

CATEGORIES = ["疼痛敏感", "焦虑等级", "配合度", "复诊意愿"]
FIELDS = ["pain_sensitive", "anxiety_level", "compliance_level", "revisit_probability"]


def render(profile):
    """
    渲染五维雷达图。profile 需含:
    pain_sensitive, anxiety_level, compliance_level, revisit_probability, communication_style
    """
    values = [profile.get(f, 50) for f in FIELDS]

    fig = go.Figure(data=[new_radar(values, CATEGORIES)])
    fig.update_layout(
        polar=dict(
            radialaxis=dict(range=[0, 100], showticklabels=False, gridcolor=COLORS["grid"]),
            angularaxis=dict(gridcolor=COLORS["grid"], tickfont_size=11),
        ),
        margin=dict(t=30, b=30, l=30, r=30),
        height=210,
    )
    apply_theme(fig)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f"沟通风格：{profile.get('communication_style', '标准')}")
