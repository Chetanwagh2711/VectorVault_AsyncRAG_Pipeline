from pathlib import Path

from app.retrieval.retriever import retrieve_documents
from app.generation.llm import generate_answer


def ask_question(question: str):

    print("\nSearching relevant documents...")

    retrieved_documents = retrieve_documents(
        question=question,
        k=3
    )

    if not retrieved_documents:
        return {
            "question": question,
            "answer": "No relevant information found.",
            "sources": []
        }

    print("Generating answer using Groq...")

    answer = generate_answer(
        question=question,
        retrieved_documents=retrieved_documents
    )

    sources = []

    for document in retrieved_documents:

        source_path = document.metadata.get("source", "Unknown")

        source = {
            "file": Path(source_path).name,
            "page": document.metadata.get("page", "Unknown"),
            "content": document.page_content
        }

        if source not in sources:
            sources.append(source)

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }