
import streamlit as st
import os
import hashlib

from history_manager import (
    load_history,
    save_history,
    clear_history
)

from rag_pipeline import (
    get_vector_store,
    add_pdf,
    ask_question,
    delete_pdf
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DocuMind AI | PDF Assistant",
    page_icon="📚",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.main-title {
    font-size: 32px;
    font-weight: 700;
    margin-bottom: 5px;
}

.subtitle {
    color: #888888;
    font-size: 15px;
    margin-bottom: 25px;
}

.section-title {
    font-size: 20px;
    font-weight: 600;
    margin-top: 15px;
    margin-bottom: 12px;
}

.document-card {
    padding: 12px;
    border-radius: 10px;
    border: 1px solid rgba(128,128,128,0.25);
    margin-bottom: 8px;
}

.source-card {
    padding: 12px;
    border-radius: 10px;
    background-color: rgba(128,128,128,0.08);
    border: 1px solid rgba(128,128,128,0.2);
    margin-bottom: 10px;
}

.status-text {
    color: #16a34a;
    font-size: 13px;
    font-weight: 600;
}

div.stButton > button {
    border-radius: 9px;
    font-weight: 500;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "vector_store" not in st.session_state:
    st.session_state.vector_store = get_vector_store()

if "documents" not in st.session_state:
    st.session_state.documents = {}

if "chat_history" not in st.session_state:
    st.session_state.chat_history = load_history()


vector_store = st.session_state.vector_store


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📚 DocuMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent PDF document assistant powered by RAG'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------------------------
# SIDEBAR - DOCUMENT MANAGEMENT
# --------------------------------------------------

st.sidebar.title("📁 Workspace")

st.sidebar.caption("Manage your PDF documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDF documents",
    type=["pdf"],
    accept_multiple_files=True
)


# --------------------------------------------------
# PDF UPLOAD AND PROCESSING
# --------------------------------------------------

if uploaded_files:

    os.makedirs("documents", exist_ok=True)

    for uploaded_file in uploaded_files:

        pdf_bytes = uploaded_file.getvalue()

        file_hash = hashlib.sha256(
            pdf_bytes
        ).hexdigest()

        if file_hash not in st.session_state.documents:

            file_path = os.path.join(
                "documents",
                file_hash[:16] + ".pdf"
            )

            with open(file_path, "wb") as f:
                f.write(pdf_bytes)

            try:

                with st.spinner(
                    f"Indexing {uploaded_file.name}..."
                ):

                    vector_store, created = add_pdf(
                        file_path,
                        file_hash,
                        uploaded_file.name
                    )

                st.session_state.documents[file_hash] = (
                    uploaded_file.name
                )

                if created:
                    st.sidebar.success(
                        f"Successfully indexed: {uploaded_file.name}"
                    )
                else:
                    st.sidebar.info(
                        f"Already indexed: {uploaded_file.name}"
                    )

            except Exception as error:

                st.sidebar.error(
                    f"Error processing {uploaded_file.name}: {error}"
                )


# --------------------------------------------------
# LOAD DOCUMENTS FROM CHROMADB
# --------------------------------------------------

stored = vector_store.get(
    include=["metadatas"]
)

for metadata in stored["metadatas"]:

    file_hash = metadata.get("file_hash")
    file_name = metadata.get("source_name")

    if file_hash and file_name:

        st.session_state.documents[file_hash] = file_name


# --------------------------------------------------
# SIDEBAR DOCUMENT LIST
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.subheader("Your Documents")

if st.session_state.documents:

    st.sidebar.caption(
        f"{len(st.session_state.documents)} document(s) indexed"
    )

    for file_hash, file_name in list(
        st.session_state.documents.items()
    ):

        with st.sidebar.container(border=True):

            st.sidebar.markdown(
                f"📄 **{file_name}**"
            )

            if st.sidebar.button(
                "Delete document",
                key="delete_" + file_hash,
                use_container_width=True
            ):

                delete_pdf(
                    vector_store,
                    file_hash
                )

                st.session_state.documents.pop(
                    file_hash,
                    None
                )

                st.session_state.chat_history = []

                clear_history()

                st.rerun()

else:

    st.sidebar.info(
        "No documents uploaded yet."
    )


# --------------------------------------------------
# SIDEBAR CHAT CONTROLS
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.subheader("Conversation")

if st.sidebar.button(
    "➕ New Conversation",
    use_container_width=True
):

    clear_history()

    st.session_state.chat_history = []

    st.rerun()


if st.sidebar.button(
    "🗑️ Clear Chat History",
    use_container_width=True
):

    clear_history()

    st.session_state.chat_history = []

    st.rerun()


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

col1, col2 = st.columns([1, 1])

with col1:

    st.markdown(
        '<div class="section-title">💬 Ask Your Documents</div>',
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        '<div class="section-title">📖 Document Preview</div>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DOCUMENT PREVIEW
# --------------------------------------------------

with col2:

    if st.session_state.documents:

        preview_options = {
            name: file_hash
            for file_hash, name
            in st.session_state.documents.items()
        }

        preview_name = st.selectbox(
            "Choose a PDF to preview",
            list(preview_options.keys()),
            key="preview_document"
        )

        preview_hash = preview_options[preview_name]

        preview_path = os.path.join(
            "documents",
            preview_hash[:16] + ".pdf"
        )

        if os.path.exists(preview_path):

            with open(preview_path, "rb") as pdf_file:
                pdf_data = pdf_file.read()

            st.pdf(
                pdf_data,
                height=570
            )

        else:

            st.warning("PDF file not found.")

    else:

        st.info(
            "Upload a PDF to preview your document here."
        )


# --------------------------------------------------
# QUESTION ANSWERING SECTION
# --------------------------------------------------

with col1:

    if st.session_state.documents:

        mode = st.radio(
            "Choose search mode",
            [
                "One selected PDF",
                "All uploaded PDFs"
            ],
            horizontal=False,
            key="search_mode"
        )

        selected_hash = None

        if mode == "One selected PDF":

            document_options = {
                name: file_hash
                for file_hash, name
                in st.session_state.documents.items()
            }

            selected_name = st.selectbox(
                "Select a document",
                list(document_options.keys()),
                key="question_document"
            )

            selected_hash = document_options[
                selected_name
            ]

        else:

            st.info(
                "Searching across all indexed documents."
            )

        question = st.text_input(
            "Your question",
            placeholder="Ask anything about your PDF...",
            key="question_input"
        )

        if st.button(
            "✨ Generate Answer",
            type="primary",
            use_container_width=True
        ):

            if question.strip():

                with st.spinner(
                    "Reading documents and generating answer..."
                ):

                    answer, sources = ask_question(
                        vector_store,
                        question,
                        selected_hash
                    )

                source_details = []

                for source in sources:

                    source_details.append({

                        "name": source.metadata.get(
                            "source_name",
                            "Unknown"
                        ),

                        "page": source.metadata.get(
                            "page",
                            0
                        ) + 1,

                        "content": source.page_content

                    })

                new_chat = {

                    "question": question,

                    "answer": answer,

                    "sources": source_details

                }

                st.session_state.chat_history.append(
                    new_chat
                )

                save_history(
                    st.session_state.chat_history
                )

            else:

                st.warning(
                    "Please enter a question first."
                )

    else:

        st.info(
            "Upload a PDF from the sidebar to start asking questions."
        )


# --------------------------------------------------
# CONVERSATION HISTORY
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-title">🗨️ Conversation History</div>',
    unsafe_allow_html=True
)


if st.session_state.chat_history:

    for index, chat in enumerate(
        st.session_state.chat_history
    ):

        with st.chat_message("user"):

            st.write(chat["question"])

        with st.chat_message("assistant"):

            st.write(chat["answer"])

            if chat.get("sources"):

                with st.expander(
                    "📚 View Retrieved Sources"
                ):

                    for source in chat["sources"]:

                        st.markdown(
                            f"""
                            <div class="source-card">
                            <b>📄 {source['name']}</b><br>
                            Page: {source['page']}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        st.write(
                            source["content"]
                        )

                        st.divider()

else:

    st.info(
        "Your conversation will appear here after asking a question."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "DocuMind AI | Built with Python, LangChain, "
    "ChromaDB, Ollama and Streamlit"
)
