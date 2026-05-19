import streamlit as st
from services.patient_service import search_patients, update_patient, delete_patient

st.set_page_config(page_title="患者管理", page_icon="📋", layout="wide")

st.title("📋 患者管理")

# 搜索栏
col_search, col_status = st.columns([3, 2])
with col_search:
    keyword = st.text_input("搜索姓名或治疗项目", placeholder="输入关键词...", label_visibility="collapsed")
with col_status:
    status_filter = st.selectbox("状态", ["全部", "在诊", "完成", "失访"], label_visibility="collapsed")

# 查询
patients, total = search_patients(keyword, status_filter)
st.caption(f"共 {total} 条记录")

# 患者列表
if patients:
    for p in patients:
        with st.container():
            c1, c2, c3, c4, c5, c6 = st.columns([2, 1.5, 1, 1.5, 1.5, 2])

            with c1:
                st.write(f"**{p['name']}**")
            with c2:
                st.write(p['treatment'])
            with c3:
                st.write(f"术后{p['days_post_op']}天")
            with c4:
                st.write(p['label'] or "-")
            with c5:
                color_map = {"在诊": "blue", "完成": "green", "失访": "red"}
                color = color_map.get(p['status'], "gray")
                st.markdown(f":{color}[{p['status']}]")
            with c6:
                st.write(f"下次: {p['next_followup']}")

            with st.expander("编辑 / 操作"):
                edit_col1, edit_col2, edit_col3 = st.columns(3)
                with edit_col1:
                    new_status = st.selectbox(
                        "状态", ["在诊", "完成", "失访"],
                        index=["在诊", "完成", "失访"].index(p['status']),
                        key=f"status_{p['id']}"
                    )
                with edit_col2:
                    new_next = st.text_input(
                        "下次回访日期", value=p['next_followup'],
                        key=f"next_{p['id']}"
                    )
                with edit_col3:
                    st.write("")
                    st.write("")
                    if st.button("保存修改", key=f"save_{p['id']}"):
                        update_patient(p['id'], status=new_status, next_followup=new_next)
                        st.rerun()

                if st.button("🗑️ 删除该患者", key=f"del_{p['id']}", type="secondary"):
                    delete_patient(p['id'])
                    st.rerun()

            st.divider()
else:
    st.info("没有找到匹配的患者")
