import streamlit as st
import requests

# --------------------------------
# API SETTINGS
# --------------------------------
API_KEY = "secret123"
NGROK_URL = "https://proadministration-genevive-nonilluminatingly.ngrok-free.dev"

HEADERS = {
    "authorization": f"Bearer {API_KEY}"
}

# --------------------------------
# SESSION STATE
# --------------------------------
if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False

if "qa_pairs" not in st.session_state:
    st.session_state.qa_pairs = []

if "summary" not in st.session_state:
    st.session_state.summary = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------
# PAGE
# --------------------------------
st.title("PDF Q&A & Summarization System")

st.header("Upload PDF")
uploaded_file = st.file_uploader("Choose a PDF", type="pdf")

# --------------------------------
# PROCESS PDF WITH LOADING EFFECT
# --------------------------------
if uploaded_file:
    if st.button("Process PDF"):
        progress = st.progress(0)
        status_text = st.empty()

        with st.spinner("⏳ Processing PDF... This may take a while, please wait."):
            # Fake progress animation while waiting
            for i in range(0, 80, 10):
                progress.progress(i)
                status_text.write(f"Processing... {i}%")

            # Real API call
            response = requests.post(
                f"{NGROK_URL}/process_pdf",
                headers=HEADERS,
                files={"pdf": uploaded_file}
            )

        progress.progress(100)
        status_text.write("Finalizing...")

        if response.status_code == 200:
            data = response.json()
            st.session_state.summary = data["summary"]
            st.session_state.qa_pairs = data["qa_pairs"]
            st.session_state.pdf_processed = True

            st.session_state.chat_history = []  # reset chat

            status_text.write("")
            st.success("✅ PDF processed successfully!")
        else:
            st.error(f"Error: {response.text}")


# --------------------------------
# DISPLAY CONTENT
# --------------------------------
if st.session_state.pdf_processed:

    # --------------------------------
    # CHAT FIRST
    # --------------------------------
    st.subheader("Chat with the PDF")

    # show chat history
    for chat in st.session_state.chat_history:
        st.markdown(f"🟦 **You:** {chat['user']}")
        st.markdown(f"🟧 **AI:** {chat['bot']}")
        st.markdown("---")

    question = st.text_input("Ask something about the document:")

    if st.button("Send Question"):
        if question.strip():

            response = requests.post(
                f"{NGROK_URL}/chat",
                headers=HEADERS,
                data={"question": question}
            )

            if response.status_code == 200:
                answer = response.json().get("answer")
                st.session_state.chat_history.append({
                    "user": question,
                    "bot": answer
                })
                st.rerun()
            else:
                st.error(f"Error: {response.text}")

    # --------------------------------
    # SUMMARY AFTER CHAT
    # --------------------------------
    st.subheader("Summary")
    st.write(st.session_state.summary)

    # --------------------------------
    # Q/A AFTER SUMMARY
    # --------------------------------
    st.subheader("Extracted Q/A Pairs")
    for qa in st.session_state.qa_pairs:
        st.markdown(f"**Q:** {qa['question']}")
        st.markdown(f"**A:** {qa['answer']}")
        st.markdown("---")
