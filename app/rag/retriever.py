from pathlib import Path

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from app.rag.embeddings import get_embeddings

BASE_DIR = Path(__file__).resolve().parents[2]
CHROMA_PATH = BASE_DIR / "chroma_db"


# 1. Load the same embedding model
embeddings = get_embeddings()


# 2. Connect to the existing ChromaDB collection
vector_store = Chroma(
    collection_name="hr_handbook",
    embedding_function=embeddings,
    persist_directory=str(CHROMA_PATH)
)


# 3. Retrieve relevant documents
def retrieve_documents(question: str, k: int = 3):

    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    return results


if __name__ == "__main__":

    question = "How many casual leaves do employees receive?"

    results = retrieve_documents(question)

    for i, doc in enumerate(results, start=1):
        print(f"\nResult {i}:")
        print(doc.page_content)
        print("Source:", doc.metadata)