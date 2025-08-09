from pydantic import BaseModel, Field
from typing import Optional

class DocumentRetrievalArgs(BaseModel):
    query: str = Field(description="Search query for document retrieval")
    file_type: str = Field(default=None, description="Filter by file type (pdf, text, image)")
    limit: int = Field(default=5, description="Maximum number of results")

class DocumentAnalysisArgs(BaseModel):
    query: str = Field(description="Analysis query or topic")
    analysis_type: str = Field(default="summary", description="Type of analysis (summary, insights, comparison, key_points)")

class MultiModalArgs(BaseModel):
    query: str = Field(description="Search query")
    content_preference: str = Field(default="any", description="Preferred content type (pdf, text, image, any)")

class QuestionAnsweringArgs(BaseModel):
    question: str = Field(description="User's question")
    context_limit: int = Field(default=3, description="Number of documents for context")

class CitationArgs(BaseModel):
    content_query: str = Field(description="Query to find content needing citation")
    citation_style: str = Field(default="apa", description="Citation format (apa, mla, chicago)")

class ContentClassificationArgs(BaseModel):
    classification_type: str = Field(default="by_topic", description="Classification type (by_topic, by_source, by_type, statistics)")

class CalculatorArgs(BaseModel):
    expression: str
    description: Optional[str] = "Mathematical expression to evaluate"

class QueryArgs(BaseModel):
    query: str
    max_results: Optional[int] = 5

class PlanArgs(BaseModel):
    task: str
    context: Optional[str] = None

class SearchArgs(BaseModel):
    query: str
    max_results: Optional[int] = 5
    search_type: Optional[str] = "general"
