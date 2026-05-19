"""AI 摘要卡片 — 纯展示。按钮点击状态由调用方处理。"""
import streamlit as st


def render(summary_text, patient_id=""):
    """
    渲染 AI 摘要。返回 (regenerate_clicked, generate_clicked)。
    调用方负责实际调用 API 并处理 rerun。
    """
    st.markdown(f"""
    <div style="background:#f3f0ff;border:1px solid #d9d1f0;border-radius:8px;padding:14px 16px;
                font-size:13px;line-height:1.7;color:#333;margin-bottom:12px;">
        {summary_text}
    </div>
    """, unsafe_allow_html=True)

    regen = st.button("🔄 重新生成", key=f"regen_{patient_id}", use_container_width=True)
    return regen


def render_empty(patient_id=""):
    """渲染空状态 + 生成按钮。返回 generate_clicked。"""
    gen = st.button("🧠 生成 AI 摘要", key=f"gen_{patient_id}", type="primary", use_container_width=True)
    return gen


def render_risk_tips(tips):
    """渲染风险提示列表。tips 为字符串列表。"""
    for tip in tips:
        st.markdown(f"""
        <div style="background:#fef0f0;border-left:3px solid #c72a2a;padding:8px 12px;
                    border-radius:4px;margin-bottom:6px;font-size:13px;">
            {tip}
        </div>
        """, unsafe_allow_html=True)


def render_risk_ok():
    """无风险提示"""
    st.success("各项指标正常，无特殊风险")


def render_risk_history(records):
    """渲染风险变更记录。records 每项需含: created_at, old_level, new_level"""
    colors = {"高风险": "#c72a2a", "中风险": "#b86e00", "低风险": "#2b7a3e"}
    for r in records[:3]:
        color = colors.get(r.get("new_level", ""), "#999")
        st.markdown(f"""
        <div style="font-size:12px;color:#6b6b6b;margin-bottom:4px;">
            {r.get('created_at','')} · {r.get('old_level','')}
            → <span style="color:{color};font-weight:600;">{r.get('new_level','')}</span>
        </div>
        """, unsafe_allow_html=True)
