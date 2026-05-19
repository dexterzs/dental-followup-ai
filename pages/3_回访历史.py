import streamlit as st
from services.followup_service import get_history, save_feedback

st.set_page_config(page_title="回访历史", page_icon="📊", layout="wide")

st.title("📊 回访历史")

# 搜索
keyword = st.text_input("搜索患者姓名", placeholder="输入姓名...")

# 查询
records, total = get_history(keyword)
st.caption(f"共 {total} 条回访记录")

if not records:
    st.info("暂无回访记录")
else:
    for r in records:
        with st.container():
            # 头部信息
            c1, c2, c3 = st.columns([2, 2, 1])
            with c1:
                st.write(f"**{r['name']}** · {r['treatment']}")
            with c2:
                st.write(r['created_at'])
            with c3:
                # 反馈状态
                if r['feedback']:
                    st.markdown(":green[已反馈]")
                else:
                    st.markdown(":orange[待反馈]")

            # 话术内容
            with st.expander("查看详情"):
                st.text_area("回访话术", value=r['message'], height=100, disabled=True, key=f"msg_{r['id']}")

                if r['feedback']:
                    st.text_area("患者回复", value=r['feedback'], height=60, disabled=True, key=f"fb_{r['id']}")
                else:
                    # 可以录入反馈
                    new_fb = st.text_area("录入患者回复", key=f"newfb_{r['id']}", height=60)
                    col_status, col_save = st.columns([2, 1])
                    with col_status:
                        new_status = st.selectbox(
                            "状态", ["保持不变", "完成", "失访"],
                            key=f"st_{r['id']}"
                        )
                    with col_save:
                        st.write("")
                        if st.button("💾 保存反馈", key=f"savefb_{r['id']}"):
                            real_status = None if new_status == "保持不变" else new_status
                            save_feedback(r['id'], new_fb, real_status)
                            st.success("已保存")
                            st.rerun()

            st.divider()
