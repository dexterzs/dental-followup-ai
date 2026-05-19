import streamlit as st
from services.followup_service import get_today_patients, save_followup
from services.ai_service import generate_message

st.set_page_config(page_title="今日回访", page_icon="💬", layout="wide")

st.title("💬 今日回访")

# 初始化 session state
if "generated" not in st.session_state:
    st.session_state.generated = {}  # patient_id -> message

patients = get_today_patients()

if not patients:
    st.info("今天没有需要回访的患者。")
else:
    st.caption(f"今日共 {len(patients)} 位患者需要回访")

    for i, p in enumerate(patients):
        pid = p['id']

        with st.container():
            c1, c2, c3, c4, c5 = st.columns([1.5, 1, 1, 1, 1.5])

            with c1:
                st.write(f"**{p['name']}**")
            with c2:
                st.write(p['treatment'])
            with c3:
                st.write(f"术后{p['days_post_op']}天")
            with c4:
                st.write(p['label'] or "-")
            with c5:
                st.write(f"回访{p['followup_count']}次")

            # 如果已生成，直接显示
            if pid in st.session_state.generated:
                msg = st.session_state.generated[pid]
                st.text_area(
                    "回访话术",
                    value=msg,
                    height=120,
                    key=f"msg_{pid}",
                    label_visibility="collapsed"
                )
                c_feedback, c_save = st.columns([4, 1])
                with c_feedback:
                    feedback = st.text_input("患者回复", key=f"fb_{pid}", placeholder="输入患者回复...")
                with c_save:
                    st.write("")
                    if st.button("💾 保存", key=f"save_{pid}"):
                        save_followup(pid, msg)
                        st.session_state.generated.pop(pid)
                        st.success("已保存")
                        st.rerun()
            else:
                if st.button("🤖 生成回访话术", key=f"gen_{pid}"):
                    with st.spinner("AI 生成中..."):
                        msg = generate_message(p)
                        st.session_state.generated[pid] = msg
                    st.rerun()

            st.divider()
