"""
牙科术后回访系统 — Dashboard
三栏工作台布局：待处理队列 | 患者工作区 | AI 辅助
"""
import streamlit as st
import plotly.graph_objects as go  # 仍需用于右栏趋势图
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(
    page_title="牙科术后回访系统",
    page_icon="🦷",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui.styles import load_global_styles
from ui.chart_theme import apply_theme, new_line_chart
from components.metric_card import render as metric
from components.patient_card import render as patient_header
from components.risk_badge import render_inline as risk_html
from components.profile_radar import render as radar
from components.timeline_view import render as timeline
from components.ai_summary_card import (
    render as ai_card, render_empty as ai_empty,
    render_risk_tips, render_risk_ok, render_risk_history,
)
from services.patient_service import (
    get_stats, search_patients, get_patient_detail, update_patient,
    get_label_distribution, get_followup_trend,
)
from services.summary_service import get_summary, generate_summary
from services.risk_service import get_risk_summary
from repositories.risk_repo import get_history as get_risk_history
from services.followup_service import get_today_patients
from services.visit_service import get_today_visits, complete_visit, get_today_stats, create_visit
from services.timeline_service import get_timeline
from services.profile_service import get_or_create_profile

load_global_styles()

# ============================================================
# 数据加载
# ============================================================
stats = get_stats()
all_patients, _ = search_patients(status="全部", page_size=100)
today_visit_list = get_today_visits()
today_followup_list = get_today_patients()
visit_stats = get_today_stats()
risk_summary = get_risk_summary()
label_data = get_label_distribution()
trend_data = get_followup_trend(14)

if "selected_visit_id" not in st.session_state:
    st.session_state.selected_visit_id = None
if "selected_patient_id" not in st.session_state:
    st.session_state.selected_patient_id = None
if "ai_summary_cache" not in st.session_state:
    st.session_state.ai_summary_cache = {}

# ---- 颜色/图标常量 ----
risk_emoji = {"高风险": "🔴", "中风险": "🟡", "低风险": "🟢"}
risk_color = {"高风险": "#c72a2a", "中风险": "#b86e00", "低风险": "#2b7a3e"}
status_color = {"在诊": "#2b6cb0", "完成": "#2b7a3e", "失访": "#c72a2a"}

# ============================================================
# 页面头部
# ============================================================
st.markdown(f"""
<div class="page-header">
    <h1>🦷 牙科术后回访系统</h1>
    <p>宝丰县中医院口腔科 · 张医生 · {datetime.now().strftime('%Y年%m月%d日 %H:%M')}</p>
</div>
""", unsafe_allow_html=True)

# ---- 顶部状态条 ----
c1, c2, c3, c4, c5, c6 = st.columns([1, 1, 1, 1, 1, 1])
with c1:
    st.metric("今日复诊", visit_stats["total"], f"{visit_stats['done']} 已完成")
with c2:
    st.metric("今日回访", stats["today_followup_count"], "位待联系")
with c3:
    st.metric("在诊患者", stats["active_count"])
with c4:
    st.metric("高风险", risk_summary["high"], delta_color="inverse")
with c5:
    st.metric("中风险", risk_summary["mid"])
with c6:
    st.metric("已完成", stats["done_count"])

st.divider()

# ============================================================
# 三栏工作台
# ============================================================
left, center, right = st.columns([1, 2, 1.2], gap="medium")

# ============================================================
# 左栏：今日待处理队列
# ============================================================
with left:
    st.markdown('<div class="section-title">📋 今日待处理</div>', unsafe_allow_html=True)

    # -- 高风险警告 --
    if risk_summary["high"] > 0:
        st.markdown(f"""
        <div style="background:#fef0f0;border:1px solid #ffd4d4;border-radius:8px;padding:10px 14px;margin-bottom:10px;">
            <div style="font-size:13px;font-weight:600;color:#c72a2a;">⚠️ 高风险 {risk_summary['high']} 人</div>
        </div>
        """, unsafe_allow_html=True)

    # -- 今日复诊 --
    st.markdown('<p style="font-size:13px;font-weight:600;color:#262626;margin:12px 0 6px 0;">🏥 今日复诊 · {}</p>'.format(visit_stats["total"]), unsafe_allow_html=True)
    pending_visits = [v for v in today_visit_list if v['visit_status'] == '待复诊']
    done_visits = [v for v in today_visit_list if v['visit_status'] == '已完成']

    for v in pending_visits[:6]:
        vid, pid = v["visit_id"], v["patient_id"]
        is_sel = (st.session_state.selected_visit_id == vid)
        btn_type = "primary" if is_sel else "secondary"
        label = f"{v['name']} · {v['visit_treatment']}"
        if st.button(label, key=f"q_visit_{vid}", use_container_width=True, type=btn_type):
            st.session_state.selected_visit_id = vid
            st.session_state.selected_patient_id = pid
            st.rerun()

    if done_visits:
        st.markdown('<p style="font-size:12px;color:#8c8c8c;margin:8px 0 4px 0;">✅ 已完成</p>', unsafe_allow_html=True)
        for v in done_visits[:3]:
            st.button(f"{v['name']} · {v['visit_treatment']}", key=f"q_done_{v['visit_id']}", use_container_width=True, disabled=True)

    # -- 今日微信回访 --
    st.markdown('<p style="font-size:13px;font-weight:600;color:#262626;margin:14px 0 6px 0;">💬 今日微信回访 · {}</p>'.format(len(today_followup_list)), unsafe_allow_html=True)
    for tp in today_followup_list[:6]:
        pid = tp["id"]
        is_sel = (st.session_state.selected_patient_id == pid and not st.session_state.selected_visit_id)
        btn_type = "primary" if is_sel else "secondary"
        label = f"{tp['name']} · {tp['treatment']} · 术后{tp['days_post_op']}天"
        if st.button(label, key=f"q_fup_{pid}", use_container_width=True, type=btn_type):
            st.session_state.selected_patient_id = pid
            st.session_state.selected_visit_id = None
            st.rerun()

    if not pending_visits and not today_followup_list:
        st.caption("今日无待处理事项")

# ============================================================
# 中栏：患者工作区
# ============================================================
with center:
    spid = st.session_state.selected_patient_id
    svid = st.session_state.selected_visit_id

    if not spid:
        st.info("👈 从左侧选择一个患者开始工作")
    else:
        detail = get_patient_detail(spid)
        if not detail:
            st.warning("患者数据读取失败")
        else:
            p = detail["patient"]
            profile = get_or_create_profile(spid)
            selected_visit = next((v for v in today_visit_list if v["visit_id"] == svid), None)

            # -- 患者信息头部 --
            patient_header(p)

            # -- 复诊操作（仅当选中复诊患者时） --
            if selected_visit:
                st.markdown("##### 🏥 复诊操作")
                with st.container(border=True):
                    opc1, opc2, opc3 = st.columns([1.5, 1.5, 1])
                    with opc1:
                        st.selectbox("项目", ["拔牙","根管","种植","修复","树脂充填"],
                                     index=["拔牙","根管","种植","修复","树脂充填"].index(selected_visit['visit_treatment'])
                                     if selected_visit['visit_treatment'] in ["拔牙","根管","种植","修复","树脂充填"] else 0,
                                     key=f"op_tr_{svid}", disabled=True)
                    with opc2:
                        next_date = st.text_input("下次复诊", value=(datetime.now()+timedelta(days=7)).strftime("%Y-%m-%d"), key=f"op_nv_{svid}")
                    with opc3:
                        note = st.text_input("备注", key=f"op_note_{svid}", placeholder="复诊情况...")
                    if st.button("✅ 完成复诊", key=f"op_ok_{svid}", type="primary", use_container_width=True):
                        complete_visit(svid, note)
                        if next_date:
                            create_visit(spid, selected_visit['visit_treatment'], next_date)
                        st.session_state.selected_visit_id = None
                        st.success(f"{p['name']} 复诊已完成")
                        st.rerun()

            # -- 五维画像 --
            if profile:
                st.markdown("##### 🧬 患者画像")
                radar(profile)

            # -- 事件时间轴 --
            st.markdown("##### 📅 事件时间轴")
            timeline(get_timeline(spid, limit=15))

# ============================================================
# 右栏：AI 辅助区
# ============================================================
with right:
    spid = st.session_state.selected_patient_id

    if not spid:
        st.info("👈 选择患者后显示 AI 分析")
    else:
        p_data = get_patient_detail(spid)
        if p_data:
            p = p_data["patient"]
            profile = get_or_create_profile(spid)

            # -- AI 患者摘要 --
            st.markdown('<div class="section-title">🤖 AI 患者摘要</div>', unsafe_allow_html=True)
            cache_key = str(spid)
            summary = st.session_state.ai_summary_cache.get(cache_key) or get_summary(spid)

            if summary:
                regen = ai_card(summary, spid)
                if regen:
                    st.session_state.ai_summary_cache[cache_key] = generate_summary(spid)
                    st.rerun()
            else:
                gen = ai_empty(spid)
                if gen:
                    st.session_state.ai_summary_cache[cache_key] = generate_summary(spid)
                    st.rerun()

            # -- 风险提示 --
            st.markdown('<div class="section-title">⚠️ 风险提示</div>', unsafe_allow_html=True)
            risk_reasons = []
            if profile:
                if profile["anxiety_level"] >= 70:
                    risk_reasons.append(f"焦虑等级 {profile['anxiety_level']}/100，建议安抚优先")
                if profile["compliance_level"] <= 35:
                    risk_reasons.append(f"配合度 {profile['compliance_level']}/100，需强调复诊")
                if profile["revisit_probability"] <= 35:
                    risk_reasons.append("复诊意愿低，主动帮预约")
            if risk_reasons:
                render_risk_tips(risk_reasons)
            else:
                render_risk_ok()

            # -- 风险变更记录 --
            st.markdown('<div class="section-title">📋 风险变更</div>', unsafe_allow_html=True)
            risk_history = get_risk_history(spid)
            if risk_history:
                render_risk_history(risk_history)
            else:
                st.caption("暂无风险变更记录")

            # -- 标签分布（全局） --
            st.markdown('<div class="section-title">📊 全院回访趋势</div>', unsafe_allow_html=True)
            if trend_data:
                df_trend = pd.DataFrame(trend_data)
                fig_line = go.Figure(data=[new_line_chart(df_trend["day"], df_trend["cnt"], "回访次数")])
                apply_theme(fig_line)
                fig_line.update_layout(margin=dict(t=5, b=5, l=5, r=5), height=180,
                                       xaxis=dict(tickfont_size=9, tickformat="%m/%d"),
                                       yaxis=dict(tickfont_size=9))
                st.plotly_chart(fig_line, use_container_width=True)
