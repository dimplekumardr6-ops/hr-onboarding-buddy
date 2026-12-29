
from langgraph.graph import StateGraph, START, END

from app.agent.state import HRState
from app.agent.nodes import (
    classify_question,
    hr_handbook,
    leave_balance,
    unknown
)


# 1. Routing function
def route_question(state: HRState):

    if state.category == "handbook":
        return "hr_handbook"

    elif state.category == "leave_balance":
        return "leave_balance"

    else:
        return "unknown"


# 2. Initialize graph
graph = StateGraph(HRState)


# 3. Register all nodes
graph.add_node("classify_question", classify_question)
graph.add_node("hr_handbook", hr_handbook)
graph.add_node("leave_balance", leave_balance)
graph.add_node("unknown", unknown)


# 4. Connect START to classifier
graph.add_edge(START, "classify_question")


# 5. Configure conditional routing
graph.add_conditional_edges(
    "classify_question",
    route_question,
    {
        "hr_handbook": "hr_handbook",
        "leave_balance": "leave_balance",
        "unknown": "unknown"
    }
)


# 6. Connect destination nodes to END
graph.add_edge("hr_handbook", END)
graph.add_edge("leave_balance", END)
graph.add_edge("unknown", END)


# 7. Compile graph
hr_graph = graph.compile()

import asyncio


async def main():

    result = await hr_graph.ainvoke({
        "question": "How many leaves do I have?",
        "employee_id": "EMP_25"
    })

    print("Category:", result["category"])
    print("Answer:", result["answer"])

# if __name__ == "__main__":

    # test_questions = [
    #     "What are the working hours?",
    #     "Who won yesterday's cricket match?"
    # ]

    # for question in test_questions:
    #     print("\nEmployee:", question)

    #     result = hr_graph.ainvoke(
    #         HRState(question=question)
    #     )

    #     print("Category:", result["category"])
    #     print("Answer:", result["answer"])
    if __name__ == "__main__":
        asyncio.run(main())