from schemas.tool_schemas import QuestionAnsweringArgs
from agents.document_retrieval_agent import run_document_retrieval


def run_question_answering(question: str, context_limit: int = 3) -> str:
    """
    Answer questions based on knowledge base content.

    Args:
        question: User's question
        context_limit: Number of documents to use for context

    Returns:
        Comprehensive answer with supporting information
    """
    try:
        # Retrieve relevant context
        context_docs = run_document_retrieval(question, limit=context_limit)

        if "No relevant documents found" in context_docs:
            return f"❓ Question: {question}\n\n❌ Answer: I couldn't find relevant information in the knowledge base to answer this question."

        # Format the answer (in a real implementation, you'd use an LLM here)
        answer = f"❓ QUESTION: {question}\n\n"
        answer += "✅ ANSWER: Based on the available knowledge base, here's what I found:\n\n"

        # Extract key information for answer construction
        answer += "📚 SUPPORTING INFORMATION:\n"
        answer += context_docs

        answer += "\n💡 CONCLUSION: "
        answer += "The answer to your question can be found in the retrieved documents above. "
        answer += "Please review the content for specific details and supporting evidence."

        return answer

    except Exception as e:
        return f"Error answering question: {str(e)}"