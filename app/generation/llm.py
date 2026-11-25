from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from app.core.config import GROQ_API_KEY


# Initialize Groq LLM.
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=GROQ_API_KEY
)


# Create a prompt template for RAG.
prompt = ChatPromptTemplate.from_template(
    """
    You are a helpful document assistant.

    Answer the user's question using ONLY the
    information provided in the context.

    If the answer is not available in the context,
    clearly say that the information is not available
    in the uploaded document.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """
)


def generate_answer(question, retrieved_documents):
    """
    Generate an answer using retrieved document context.
    """

    # Combine retrieved chunks into one context.
    context = "\n\n".join(
        document.page_content
        for document in retrieved_documents
    )

    # Insert context and question into the prompt.
    formatted_prompt = prompt.format(
        context=context,
        question=question
    )

    # Send the prompt to Groq.
    response = llm.invoke(formatted_prompt)

    return response.content


if __name__ == "__main__":

    from app.retrieval.retriever import retrieve_documents

    # Ask a question about your PDF.
    question = "What is the main topic of this document?"

    # Retrieve relevant chunks.
    retrieved_documents = retrieve_documents(question, k=3)

    # Generate the final answer.
    answer = generate_answer(
        question,
        retrieved_documents
    )

    print("\n========== RAG ANSWER ==========\n")
    print(answer)