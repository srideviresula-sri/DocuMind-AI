
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma


DB_DIRECTORY = "./chroma_db"
COLLECTION_NAME = "multi_pdf_knowledge_base"


embeddings = OllamaEmbeddings(
    model="embeddinggemma"
)

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


def get_vector_store():

    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=DB_DIRECTORY,
        embedding_function=embeddings
    )


def add_pdf(pdf_path, file_hash, file_name):

    vector_store = get_vector_store()

    # Check whether the PDF is already indexed
    existing = vector_store.get(
        where={"file_hash": file_hash}
    )

    if existing["ids"]:
        return vector_store, False

    # Load PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    if not documents:
        raise ValueError("PDF contains no readable text.")

    # Split text
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks were generated.")

    # Attach document information to every chunk
    for chunk in chunks:
        chunk.metadata["file_hash"] = file_hash
        chunk.metadata["source_name"] = file_name

    # Add chunks to ChromaDB
    ids = [
        f"{file_hash}_{index}"
        for index in range(len(chunks))
    ]

    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    return vector_store, True


def retrieve_context(
    vector_store,
    question,
    selected_hash=None
):

    search_filter = None

    if selected_hash:
        search_filter = {
            "file_hash": selected_hash
        }

    results = vector_store.similarity_search(
        question,
        k=4,
        filter=search_filter
    )

    return results


def generate_answer(context, question):

    context_text = "\n\n".join(
        [
            f"Document: {doc.metadata.get('source_name', 'Unknown')}\n"
            f"Page: {doc.metadata.get('page', 0) + 1}\n"
            f"Content: {doc.page_content}"
            for doc in context
        ]
    )

    prompt = f"""
You are a document question-answering assistant.

Answer using only the retrieved document context.

Instructions:
1. Do not invent facts.
2. Do not use outside knowledge.
3. If the context does not contain the answer,
   say that the information was not found.
4. If multiple documents provide relevant information,
   combine their information clearly.
5. Give a simple and accurate answer.

Retrieved Context:
{context_text}

Question:
{question}

Answer:
"""

    response = llm.invoke(prompt)

    return response.content


def ask_question(
    vector_store,
    question,
    selected_hash=None
):

    context = retrieve_context(
        vector_store,
        question,
        selected_hash
    )

    if not context:
        return (
            "No relevant information was found "
            "in the selected documents.",
            []
        )

    answer = generate_answer(
        context,
        question
    )

    return answer, context


def delete_pdf(vector_store, file_hash):

    existing = vector_store.get(
        where={"file_hash": file_hash}
    )

    if existing["ids"]:
        vector_store.delete(ids=existing["ids"])
