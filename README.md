
# 📚 DocuMind AI – Multi-PDF RAG Assistant

DocuMind AI is a PDF-based question-answering application that uses Retrieval-Augmented Generation (RAG) to provide answers from uploaded documents. Users can upload multiple PDF files, ask questions about their content, and receive answers based on relevant information retrieved from those documents.

## 🚀 Features

- Upload and process multiple PDF documents.
- Ask questions about uploaded PDF content.
- Search within one selected PDF or across all uploaded PDFs.
- Extract and split PDF text into smaller chunks.
- Generate document embeddings using Ollama.
- Store and retrieve embeddings using ChromaDB.
- Generate context-based answers using Llama 3.2.
- Preview uploaded PDF documents within the application.
- View retrieved document sources and page numbers.
- Maintain conversation history.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | User interface |
| LangChain | RAG pipeline |
| Ollama | Local model integration |
| Llama 3.2 | Answer generation |
| EmbeddingGemma | Text embeddings |
| ChromaDB | Vector database |
| PyPDF | PDF text extraction |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/srideviresula-sri/DocuMind-AI.git
cd DocuMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download Ollama from:

https://ollama.com/download

### 5. Download the required models

```bash
ollama pull llama3.2
ollama pull embeddinggemma
```

Make sure Ollama is running before starting the application.

### 6. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 📂 Project Structure

```text
DocuMind-AI/
│
├── app.py
├── rag_pipeline.py
├── history_manager.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── documents/
└── chroma_db/
```

## 🔄 How It Works

1. Upload one or more PDF documents.
2. Extract text from the uploaded documents.
3. Split the extracted text into smaller chunks.
4. Generate embeddings for the text chunks.
5. Store the embeddings in ChromaDB.
6. Enter a question about the uploaded documents.
7. Retrieve relevant chunks using similarity search.
8. Pass the retrieved context to the Llama 3.2 model.
9. Generate an answer based on the retrieved document content.

## 💡 Project Objective

The objective of DocuMind AI is to make information retrieval from PDF documents easier by combining vector-based similarity search with Large Language Models through Retrieval-Augmented Generation.

## 👩‍💻 Author

**Sridevi Resula**

Computer Science and Engineering Student

GitHub: https://github.com/srideviresula-sri

---

*Developed as a learning and portfolio project.*
