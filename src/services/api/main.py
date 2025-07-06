"""
FastAPI main application.

REST API for battery literature GraphRAG service.
"""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Battery Literature GraphRAG API",
    description="API for querying battery research literature using GraphRAG",
    version="0.1.0"
)

class QueryRequest(BaseModel):
    query: str
    k: int = 10
    radius: int = 2

class QueryResponse(BaseModel):
    answer: str
    citations: list
    confidence: float

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.post("/query", response_model=QueryResponse)
async def query_literature(request: QueryRequest):
    """Query battery literature using GraphRAG."""
    # TODO: Implement GraphRAG query processing
    return QueryResponse(
        answer="Not implemented yet",
        citations=[],
        confidence=0.0
    ) 