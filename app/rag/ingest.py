from pathlib import Path

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from app.rag.embeddings import get_embeddings

BASE_DIR = Path(__file__).resolve().parents[2]
DOCUMENTS_PATH = BASE_DIR / "data" / "documents"
CHROMA_PATH = BASE_DIR / "chroma_db"

def ingest_documents():

    # 1. Load documents
    loader = DirectoryLoader(
        str(DOCUMENTS_PATH),
        glob="*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )

    documents = loader.load()

    print(f"Loaded {len(documents)} documents")

    # 2. Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks")

    # 3. call embeddings
    embeddings=get_embeddings()

    # 4. Store embeddings in ChromaDB
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_PATH),
        collection_name="hr_handbook"
    )

    print("Documents successfully stored in ChromaDB!")

    return vector_store


if __name__ == "__main__":
    ingest_documents()