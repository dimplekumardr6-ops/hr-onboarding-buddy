
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.agent.state import HRState
from app.rag.generator import llm, generate_answer
from app.mcp_server.client import get_leave_balance

# 1. Classification prompt
classification_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an HR question classifier.

        Classify the employee question into one of these categories:

        1. handbook
        2. leave_balance
        3. unknown

        Rules:
        - handbook: Questions about leave policies, working hours,
          holidays, IT setup and onboarding.
        - leave_balance: Questions asking about an employee's
          available leave balance.
        - unknown: Questions unrelated to these HR services.

        Return ONLY the category name.
        """
    ),
    ("human", "{question}")
])


# 2. Classification chain
classification_chain = (
    classification_prompt
    | llm
    | StrOutputParser()
)


# 3. Classification node
def classify_question(state: HRState):
    category = classification_chain.invoke({
        "question": state.question
    })

    return {
        "category": category.strip().lower()
    }


# 4. HR handbook node
def hr_handbook(state: HRState):
    answer = generate_answer(state.question)

    return {
        "answer": answer
    }


# 5. Leave balance node
async  def leave_balance(state: HRState):
    leave=await get_leave_balance(state.employee_id)
    return{
        "answer":(
            f"You have {leave['casual_leave']} casual leaves "
            f"and {leave['sick_leave']} sick leaves remaining."
        )
    }
    


# 6. Unknown question node
def unknown(state: HRState):
    return {
        "answer": (
            "Sorry, I can only help with HR handbook information "
            "and employee leave balance."
        )
    }


# 7. Test classification independently
if __name__ == "__main__":

    state = HRState(
        question="How many casual leaves do I have?"
    )

    result = classify_question(state)

    print(result)
