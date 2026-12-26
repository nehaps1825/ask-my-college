import csv
import hmac
from pathlib import Path
import uuid

import streamlit as st
from ingest import DATA_DIR, index_pdf
from rag import ask

FEEDBACK_FILE = Path(__file__).resolve().parent / "feedback.csv"


def save_feedback(message_id, rating):
    message = next(
        entry
        for entry in st.session_state.chat_history
        if entry["id"] == message_id
    )
    comment = st.session_state.get(f"feedback_comment_{message_id}", "").strip()

    with FEEDBACK_FILE.open("a", encoding="utf-8", newline="") as feedback_file:
        writer = csv.DictWriter(
            feedback_file,
            fieldnames=["question", "answer", "rating", "comment"],
        )
        if feedback_file.tell() == 0:
            writer.writeheader()
        writer.writerow(
            {
                "question": message["question"],
                "answer": message["answer"],
                "rating": rating,
                "comment": comment,
            }
        )

    message["rating"] = rating
    message["comment"] = comment


st.session_state.setdefault("chat_history", [])
st.session_state.setdefault("admin_authenticated", False)

with st.sidebar:
    st.subheader("Admin")

    if st.session_state.admin_authenticated:
        if st.button("Log out", key="admin_logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

        with st.form("admin_upload_form"):
            uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
            upload_submitted = st.form_submit_button("Upload and index")

        if upload_submitted:
            if uploaded_file is None:
                st.error("Choose a PDF to upload.")
            else:
                filename = Path(uploaded_file.name).name
                if Path(filename).suffix.lower() != ".pdf":
                    st.error("Only PDF files can be uploaded.")
                else:
                    DATA_DIR.mkdir(parents=True, exist_ok=True)
                    pdf_path = DATA_DIR / filename
                    content = uploaded_file.getvalue()

                    if pdf_path.exists() and pdf_path.read_bytes() != content:
                        st.error(
                            "A different file with this name already exists in data/. "
                            "Rename the PDF before uploading it."
                        )
                    else:
                        if not pdf_path.exists():
                            pdf_path.write_bytes(content)
                        with st.spinner("Indexing PDF..."):
                            index_pdf(pdf_path)
                        st.success(f"Uploaded and indexed {filename}.")
    else:
        with st.form("admin_login_form"):
            password = st.text_input("Admin password", type="password")
            login_submitted = st.form_submit_button("Log in")

        if login_submitted:
            if "admin_password" not in st.secrets:
                st.error(
                    "Admin login is not configured. Add admin_password to "
                    ".streamlit/secrets.toml."
                )
            elif hmac.compare_digest(password, st.secrets["admin_password"]):
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Incorrect admin password.")

st.title("Ask My College")
question = st.chat_input("Ask about syllabus, exams, rules...")

if question:
    with st.spinner("Searching..."):
        answer, sources = ask(question)

    st.session_state.chat_history.append(
        {
            "id": uuid.uuid4().hex,
            "question": question,
            "answer": answer,
            "sources": sources,
            "rating": "",
            "comment": "",
        }
    )

for message in st.session_state.chat_history:
    with st.chat_message("user"):
        st.write(message["question"])

    with st.chat_message("assistant"):
        st.write(message["answer"])
        st.caption("Searched in: " + "; ".join(message["sources"]))

        if message["rating"]:
            st.caption(f"Feedback saved: {message['rating']}")
            if message["comment"]:
                st.caption("Comment: " + message["comment"])
        else:
            st.text_area(
                "Optional comment",
                key=f"feedback_comment_{message['id']}",
            )
            with st.container(horizontal=True):
                st.button(
                    "Helpful",
                    key=f"feedback_helpful_{message['id']}",
                    on_click=save_feedback,
                    args=(message["id"], "helpful"),
                )
                st.button(
                    "Not helpful",
                    key=f"feedback_not_helpful_{message['id']}",
                    on_click=save_feedback,
                    args=(message["id"], "not helpful"),
                )