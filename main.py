import streamlit as st
import requests
import json

st.set_page_config(page_title="مساعد Acadex الذكي", page_icon="🎓")
st.title("🎓 مساعد Acadex الذكي")

default_key = st.secrets.get("DIFY_API_KEY", "")
with st.sidebar:
    api_key = st.text_input("مفتاح Dify API", value=default_key, type="password")
    if st.button("مسح المحادثة"):
        st.session_state.messages = []
        st.session_state.conversation_id = ""
        st.rerun()

BASE_URL = "https://api.dify.ai/v1"

if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = ""

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("اكتب سؤالك هنا..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    headers = {"Authorization": f"Bearer {api_key.strip()}"}
    payload = {
        "inputs": {},
        "query": prompt,
        "response_mode": "streaming",
        "conversation_id": st.session_state.conversation_id,
        "user": "acadex-user"
    }

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""
        raw_events = []
        res = requests.post(f"{BASE_URL}/chat-messages", headers=headers, json=payload, stream=True)
        
        if res.status_code == 200:
            for line in res.iter_lines():
                if line:
                    decoded = line.decode("utf-8")
                    raw_events.append(decoded)
                    if decoded.startswith("data: "):
                        try:
                            data = json.loads(decoded[6:])
                            if data.get("event") in ["agent_message", "message", "agent_thought"]:
                                full_reply += data.get("answer", "") or data.get("thought", "")
                                placeholder.markdown(full_reply + "▌")
                            if data.get("event") == "error":
                                st.error(f"خطأ من Dify: {data.get('message')}")
                            if data.get("conversation_id"):
                                st.session_state.conversation_id = data["conversation_id"]
                        except Exception:
                            pass
            if full_reply:
                placeholder.markdown(full_reply)
                st.session_state.messages.append({"role": "assistant", "content": full_reply})
            else:
                st.warning("لم يصل نص من الوكيل. تفاصيل الاستجابة من Dify:")
                st.code("\n".join(raw_events[:10]))
        else:
            st.error(f"خطأ ({res.status_code}): {res.text}")
