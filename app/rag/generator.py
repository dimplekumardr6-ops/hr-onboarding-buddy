import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.rag.retriever import retrieve_documents

load_dotenv()

api_key=os.getenv("GROQ_API_KEY")

model=os.getenv("GROQ_MODEL_NAME")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing in .env")

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an HR Onboarding Assistant.

        Answer questions using ONLY the provided HR handbook context.

        Rules:
        1. Never invent company policies.
        2. Do not make assumptions.
        3. If the answer is unavailable in the context,
           respond: "I couldn't find this information in the HR handbook."
        4. Never disclose another employee's private information.
        5. Keep answers simple and clear.
        6. If the context contains related information but does not
        provide the exact requested detail, explain what the
        handbook does say and clearly mention what is missing.
        """
    ),
    (
        "human",
        """
        Context:
        {context}

        Employee Question:
        {question}
        """
    )
])

llm = ChatGroq(
    model=model,
    temperature=0,
    api_key=api_key
)

chain = prompt | llm | StrOutputParser()

def generate_answer(question: str) -> str:

    documents = retrieve_documents(question, k=3)

    if not documents:
        return "I couldn't find this information in the HR handbook."

    context = "\n\n".join(
        document.page_content for document in documents
    )
    print("RETRIEVED CONTEXT:")
    print(context)

    print("USER QUESTION:", question)

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return response

if __name__ == "__main__":
    question = "How many holidays are available this year?"
    response = generate_answer(question)
    print(response)