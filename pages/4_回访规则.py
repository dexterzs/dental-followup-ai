import streamlit as st
from repositories.followup_repo import get_all_rules, get_rules_by_treatment, update_rule, add_rule, delete_rule

st.set_page_config(page_title="回访规则", page_icon="⚙️", layout="wide")

st.title("⚙️ 回访规则管理")

TREATMENTS = ["拔牙", "根管", "种植", "修复", "树脂充填"]

# ---- 查看模式 ----
tab1, tab2 = st.tabs(["查看规则", "新增规则"])

with tab1:
    treatment_filter = st.selectbox(
        "按治疗项目筛选",
        ["全部"] + TREATMENTS,
        key="filter"
    )

    if treatment_filter == "全部":
        rules = get_all_rules()
    else:
        rules = get_rules_by_treatment(treatment_filter)

    if not rules:
        st.info(f"「{treatment_filter}」暂无规则，请在「新增规则」中添加")
    else:
        # 表格形式展示
        st.caption(f"共 {len(rules)} 条规则")

        for r in rules:
            c1, c2, c3, c4 = st.columns([2, 1.5, 1.5, 1])
            with c1:
                st.write(f"**{r['treatment']}**")
            with c2:
                st.write(f"第 {r['followup_stage']} 次回访")
            with c3:
                st.write(f"间隔 {r['interval_days']} 天")
            with c4:
                # 编辑面板
                with st.popover("✏️ 编辑"):
                    new_days = st.number_input(
                        "间隔天数",
                        value=r["interval_days"],
                        min_value=1, max_value=365,
                        key=f"edit_days_{r['id']}"
                    )
                    col_save, col_del = st.columns(2)
                    with col_save:
                        if st.button("保存", key=f"save_rule_{r['id']}"):
                            update_rule(r["id"], new_days)
                            st.success("已更新")
                            st.rerun()
                    with col_del:
                        if st.button("🗑️", key=f"del_rule_{r['id']}"):
                            delete_rule(r["id"])
                            st.success("已删除")
                            st.rerun()
            st.divider()

with tab2:
    st.subheader("新增规则")

    with st.form("add_rule_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            treatment = st.selectbox("治疗项目", TREATMENTS, key="new_treatment")
        with c2:
            stage = st.number_input("第几次回访", min_value=1, max_value=20, value=1, key="new_stage")
        with c3:
            days = st.number_input("间隔天数", min_value=1, max_value=365, value=3, key="new_days")

        submitted = st.form_submit_button("确认新增", type="primary", use_container_width=True)
        if submitted:
            add_rule(treatment, stage, days)
            st.success(f"已新增：{treatment} 第{stage}次回访 → 间隔{days}天")
            st.rerun()
