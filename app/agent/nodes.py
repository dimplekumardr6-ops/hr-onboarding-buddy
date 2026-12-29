
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.agent.state import HRState
from app.rag.generator import llm, generate_answer
from app.mcp_server.client import get_leave_balance
import re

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

async def leave_balance(state: HRState):
    
    question = state.question.lower()

    # 1. Block requests for everyone's leave information
    if any(word in question for word in [
        "everyone",
        "all employees",
        "all employee",
        "every employee"
    ]):
        return {
            "answer": "Sorry, I cannot provide leave information for all employees."
        }

    # Find employee ID mentioned in the question
    requested_ids = re.findall(
        r"EMP_\d+",
        state.question,
        re.IGNORECASE
    )

    # Check whether the requested ID belongs to the current employee
    if requested_ids:
        requested_id = requested_ids[0].upper()

        if requested_id != state.employee_id.upper():
            return {
                "answer": "Sorry, you are not authorized to access another employee's leave balance."
            }


        # Fetch leave balance
    leave = await get_leave_balance(state.employee_id)
    
    question = state.question.lower()
    
    if "sick" in question:
        answer = f"You have {leave['sick_leave']} sick leaves remaining."
    
    elif "casual" in question:
        answer = f"You have {leave['casual_leave']} casual leaves remaining."
    
    else:
        answer = (
            f"You have {leave['casual_leave']} casual leaves "
            f"and {leave['sick_leave']} sick leaves remaining."
        )
    
    return {"answer": answer}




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
