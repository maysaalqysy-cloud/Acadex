import streamlit as st
import requests
import json

API_KEY = st.secrets["DIFY_API_KEY"]
BASE_URL = "https://api.dify.ai/v1"

st.set_page_config(page_title="مساعد Acadex الذكي", page_icon="🎓")
st.title("🎓 مساعد Acadex الذكي")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = ""

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

uploaded_file = st.file_uploader("ارفق صورة (اختياري)", type=["png", "jpg", "jpeg"])

if prompt := st.chat_input("اكتب سؤالك هنا..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        if uploaded_file:
            st.image(uploaded_file, width=250)

    headers = {"Authorization": f"Bearer {API_KEY}"}
    files_payload = []

    if uploaded_file is not None:
        upload_res = requests.post(
            f"{BASE_URL}/files/upload",
            headers=headers,
            files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)},
            data={"user": "acadex-user"}
        )
        if upload_res.status_code == 201:
            file_id = upload_res.json().get("id")
            files_payload.append({
                "type": "image",
                "transfer_method": "local_file",
                "upload_file_id": file_id
            })

    payload = {
        "inputs": {},
        "query": prompt,
        "response_mode": "streaming",
        "conversation_id": st.session_state.conversation_id,
        "user": "acadex-user",
        "files": files_payload
    }

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""
        res = requests.post(f"{BASE_URL}/chat-messages", headers=headers, json=payload, stream=True)
        
        if res.status_code == 200:
            for line in res.iter_lines():
                if line:
                    decoded = line.decode("utf-8")
                    if decoded.startswith("data: "):
                        try:
                            data = json.loads(decoded[6:])
                            if data.get("event") in ["agent_message", "message"]:
                                full_reply += data.get("answer", "")
                                placeholder.markdown(full_reply + "▌")
                            if data.get("conversation_id"):
                                st.session_state.conversation_id = data["conversation_id"]
                        except Exception:
                            pass
            placeholder.markdown(full_reply if full_reply else "تمت المعالجة.")
            st.session_state.messages.append({"role": "assistant", "content": full_reply})
        else:
            st.error(f"خطأ ({res.status_code}): {res.text}")
