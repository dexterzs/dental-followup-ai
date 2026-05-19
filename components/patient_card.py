"""患者信息卡片 — 头像 + 姓名 + 治疗 + 状态/风险 badge"""
import streamlit as st
from components.risk_badge import render_inline as risk_html

STATUS_COLOR = {"在诊": "#2b6cb0", "完成": "#2b7a3e", "失访": "#c72a2a"}


def render(patient):
    """渲染患者信息头部。patient 需含: name, treatment, days_post_op, followup_count, status, risk_level"""
    st.markdown(f"""
    <div class="content-card">
        <div style="display:flex;align-items:center;justify-content:space-between;">
            <div style="display:flex;align-items:center;">
                <div style="width:44px;height:44px;background:#2b6cb0;border-radius:50%;
                            display:flex;align-items:center;justify-content:center;
                            color:#fff;font-size:20px;font-weight:600;margin-right:14px;">
                    {patient.get('name', '?')[0]}
                </div>
                <div>
                    <div style="font-size:18px;font-weight:700;">{patient.get('name', '')}</div>
                    <div style="font-size:13px;color:#6b6b6b;">
                        {patient.get('treatment', '')} · 术后{patient.get('days_post_op', 0)}天 · 回访{patient.get('followup_count', 0)}次
                    </div>
                </div>
            </div>
            <div style="display:flex;gap:8px;">
                <span style="background:#e8f0fb;color:{STATUS_COLOR.get(patient.get('status',''),'#999')};
                             padding:3px 12px;border-radius:4px;font-size:12px;font-weight:600;">
                    {patient.get('status', '')}
                </span>
                {risk_html(patient.get('risk_level', '低风险'))}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_compact(patient):
    """紧凑行：仅姓名 + 治疗 + 术后天数 + 风险"""
    st.markdown(f"""
    <div style="display:flex;align-items:center;justify-content:space-between;
                padding:8px 12px;border-radius:6px;border:1px solid #f0f0f0;margin-bottom:4px;">
        <div>
            <span style="font-weight:600;">{patient.get('name','')}</span>
            <span style="font-size:12px;color:#6b6b6b;"> · {patient.get('treatment','')} · 术后{patient.get('days_post_op',0)}天</span>
        </div>
        {risk_html(patient.get('risk_level', '低风险'))}
    </div>
    """, unsafe_allow_html=True)
