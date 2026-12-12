import streamlit as st
import requests

API_KEY = "app-CTGPhLFJOD1mpFXEdmqCY8QN"
BASE_URL = "https://api.dify.ai/v1"

st.set_page_config(page_title="Acadex AI", page_icon="🎓")
st.title("🎓 مساعد Acadex الذكي")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

uploaded_image = st.file_uploader("أرفق صورة (اختياري)", type=["png", "jpg", "jpeg"])

if prompt := st.chat_input("اكتب سؤالك هنا..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_image:
            st.image(uploaded_image, width=250)

    with st.chat_message("assistant"):
        with st.spinner("جاري التفكير..."):
            headers = {"Authorization": f"Bearer {API_KEY}"}
            files_payload = []

            if uploaded_image:
                upload_res = requests.post(
                    f"{BASE_URL}/files/upload",
                    headers=headers,
                    files={"file": (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)},
                    data={"user": "student_1"}
                )
                if upload_res.status_code == 201:
                    files_payload.append({
                        "type": "image",
                        "transfer_method": "local_file",
                        "upload_file_id": upload_res.json().get("id")
                    })

            res = requests.post(
                f"{BASE_URL}/chat-messages",
                headers={**headers, "Content-Type": "application/json"},
                json={
                    "inputs": {},
                    "query": prompt,
                    "response_mode": "blocking",
                    "user": "student_1",
                    "files": files_payload
                }
            )

            if res.status_code == 200:
                answer = res.json().get("answer")
            else:
                answer = f"خطأ ({res.status_code}): {res.text}"

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})