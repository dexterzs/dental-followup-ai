"""事件时间轴列表 — 纯展示"""
import streamlit as st

EVENT_CFG = {
    "微信回访": {"icon": "💬", "bg": "#e8f0fb"},
    "患者反馈": {"icon": "📩", "bg": "#edf7ee"},
    "风险升级": {"icon": "⚠️", "bg": "#fef0f0"},
    "到院复诊": {"icon": "🏥", "bg": "#f5f6f8"},
    "AI摘要":   {"icon": "🤖", "bg": "#f3f0ff"},
    "失访":     {"icon": "🚫", "bg": "#fef0f0"},
    "初诊":     {"icon": "🆕", "bg": "#e6fffb"},
    "系统备注": {"icon": "📝", "bg": "#fafafa"},
}
DEFAULT_CFG = {"icon": "📌", "bg": "#fafafa"}


def render(events, max_items=12):
    """
    渲染时间轴列表。events 列表中每条需含:
    event_type, title, content, created_at
    """
    if not events:
        st.caption("暂无事件记录")
        return

    for ev in events[:max_items]:
        cfg = EVENT_CFG.get(ev.get("event_type", ""), DEFAULT_CFG)
        st.markdown(f"""
        <div class="timeline-item">
            <div class="timeline-col-dot">
                <span style="font-size:13px;">{cfg['icon']}</span>
            </div>
            <div class="timeline-col-content" style="background:{cfg['bg']};">
                <div style="display:flex;justify-content:space-between;">
                    <span class="timeline-title">{ev.get('title', '')}</span>
                    <span class="timeline-time">{ev.get('created_at', '')}</span>
                </div>
                <div class="timeline-body">{ev.get('content', '')[:80]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
