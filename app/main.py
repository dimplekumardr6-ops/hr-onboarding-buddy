
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import logging

from app.agent.graph import hr_graph

# Create FastAPI application
app = FastAPI(
    title="HR Onboarding Buddy API",
    description="AI-powered HR assistant",
    version="1.0.0"
)

logger = logging.getLogger(__name__)


# Request model
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    employee_id: str = "EMP_81"


# Response model
class AskResponse(BaseModel):
    category: str | None = None
    answer: str


# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "HR Onboarding Buddy API is running"
    }


# Ask HR assistant endpoint
@app.post("/ask", response_model=AskResponse)
async def ask_hr(request: AskRequest):

    try:
        # Send question to LangGraph
        result = await hr_graph.ainvoke({
            "question": request.question,
            "employee_id": request.employee_id
        })

        # Return answer
        return AskResponse(
            category=result.get("category"),
            answer=result.get("answer", "")
        )

    except Exception:
        logger.exception("Error while processing HR question")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again."
        )
