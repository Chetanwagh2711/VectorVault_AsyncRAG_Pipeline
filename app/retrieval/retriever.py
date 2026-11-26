from langchain_qdrant import QdrantVectorStore

from app.core.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_COLLECTION
)

from app.ingestion.embeddings import get_embedding_model


def get_vector_store():

    embedding_model = get_embedding_model()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embedding_model,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=QDRANT_COLLECTION
    )

    return vector_store


def retrieve_documents(question: str, k: int = 3):

    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    print(f"\nRetrieved {len(results)} relevant chunks.")

    return results