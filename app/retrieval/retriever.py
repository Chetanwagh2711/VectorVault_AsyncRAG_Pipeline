from langchain_qdrant import QdrantVectorStore

from app.core.config import (
    QDRANT_URL,
    QDRANT_COLLECTION
)

from app.ingestion.embeddings import get_embedding_model


def get_vector_store():
    """
    Connect to the existing Qdrant collection.
    We use from_existing_collection because
    our document vectors are already stored.
    """

    embedding_model = get_embedding_model()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embedding_model,
        url=QDRANT_URL,
        collection_name=QDRANT_COLLECTION
    )

    return vector_store


def retrieve_documents(question: str, k: int = 3):
    """
    Retrieve the most relevant document chunks
    for a given user question.

    Args:
        question: User's question.
        k: Number of relevant chunks to retrieve.
    """

    # Connect to the existing vector database.
    vector_store = get_vector_store()

    # Search for semantically similar document chunks.
    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    print(f"\nRetrieved {len(results)} relevant chunks.")

    return results


if __name__ == "__main__":

    # Ask a question related to your uploaded PDF.
    question = "What is the main topic of this document?"

    # Retrieve relevant chunks.
    documents = retrieve_documents(question, k=3)

    # Display retrieved information.
    for index, document in enumerate(documents, start=1):

        print(f"\n--- Retrieved Chunk {index} ---")

        print("Content:")
        print(document.page_content)

        print("\nMetadata:")
        print(document.metadata)