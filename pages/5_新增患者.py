import streamlit as st
from services.patient_service import add_patient

st.set_page_config(page_title="新增患者", page_icon="➕", layout="wide")

st.title("➕ 新增患者")

with st.form("add_form"):
    name = st.text_input("姓名 *", placeholder="请输入患者姓名")

    col_t, col_d = st.columns(2)
    with col_t:
        treatment = st.selectbox("治疗项目 *", ["拔牙", "根管", "种植", "修复", "树脂充填"])
    with col_d:
        days = st.number_input("术后天数", min_value=0, max_value=365, value=1)

    col_l, col_n = st.columns(2)
    with col_l:
        label = st.selectbox("患者标签", ["", "怕疼", "高焦虑", "不爱复诊"])
    with col_n:
        next_date = st.text_input("下次回访日期", placeholder="默认今天，如 2026-05-15")

    submitted = st.form_submit_button("确认新增", type="primary", use_container_width=True)
    if submitted:
        if not name.strip():
            st.error("请填写患者姓名")
        else:
            add_patient(name.strip(), treatment, days, label, next_date if next_date else None)
            st.success(f"已新增患者：{name}")
            st.rerun()
