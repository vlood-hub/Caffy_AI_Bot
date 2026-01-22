import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_postgres.vectorstores import PGVector
from langchain_openai import OpenAIEmbeddings, ChatOpenAI

from database import settings

env_path = Path(__file__).parent / ".venv" / ".env"
pdf_path = Path(__file__).parent / "data"
folders = ["coffee_blogs", "coffee_cards"]

load_dotenv(dotenv_path=env_path)
API_KEY = os.getenv("OPENAI_API_KEY")

def create_vector_data():

    # Sammle alle PDF-Dateien aus beiden Ordnern
    pdf_files = []
    for folder in folders:
        current_path = pdf_path / folder
        # rglob("* .pdf") findet alle PDFs, auch in tieferen Unterordnern
        pdf_files.extend(list(current_path.rglob("*.pdf")))

    # Load
    docs = []
    for pdf in pdf_files:
        loader = PyPDFLoader(str(pdf))
        docs.extend(loader.load())

    print(f"Loaded {len(docs)} documents!")

    # Split
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " ", ""]
)
    chunks = text_splitter.split_documents(docs)
    print(f"Document split into {len(chunks)} chunks!")

    # Embed & Store
    print("Creating vector store...")
    vectorstore = PGVector.from_documents(
        documents=chunks,
        embedding=OpenAIEmbeddings(api_key=API_KEY, model="text-embedding-3-small", dimensions=1536),
        collection_name="pdf_documents",
        connection=settings.DATABASE_psycopg,
        use_jsonb=True,
)
    print("Vector store created successfully")

def get_vector_data():
    vectorstore = PGVector(
        embeddings=OpenAIEmbeddings(api_key=API_KEY, model="text-embedding-3-small", dimensions=1536),
        collection_name="pdf_documents",
        connection=settings.DATABASE_psycopg,
        use_jsonb=True
)
    # setup_rag_components:
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5}) # 4 by default

    model = ChatOpenAI(
        api_key=API_KEY,
        model="gpt-4.1-mini",
        temperature=0.7,
        max_tokens=300
)

    return retriever, model, vectorstore