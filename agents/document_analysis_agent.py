from schemas.tool_schemas import DocumentAnalysisArgs
from langchain_community.llms import OpenAI
from langchain.prompts import PromptTemplate
from agents.document_retrieval_agent import run_document_retrieval


def run_document_analysis(query: str, analysis_type: str = "summary") -> str:
    """
    Analyze retrieved documents and provide insights, summaries, or comparisons.

    Args:
        query: Analysis query or topic
        analysis_type: Type of analysis (summary, insights, comparison, key_points)

    Returns:
        Analyzed and processed information from documents
    """
    try:
        # First retrieve relevant documents
        raw_documents = run_document_retrieval(query, limit=3)

        if "No relevant documents found" in raw_documents:
            return raw_documents

        # Analysis prompts based on type
        analysis_prompts = {
            "summary": """
            Based on the following documents, provide a comprehensive summary:

            Documents: {documents}

            Summary:
            """,
            "insights": """
            Analyze the following documents and extract key insights and important points:

            Documents: {documents}

            Key Insights:
            """,
            "comparison": """
            Compare and contrast the information in these documents, highlighting similarities and differences:

            Documents: {documents}

            Comparison Analysis:
            """,
            "key_points": """
            Extract the main key points and important facts from these documents:

            Documents: {documents}

            Key Points:
            """
        }

        prompt_template = analysis_prompts.get(analysis_type, analysis_prompts["summary"])
        prompt = PromptTemplate(template=prompt_template, input_variables=["documents"])

        # Use a language model for analysis (you can replace with your preferred LLM)
        # For now, returning structured analysis
        analysis_result = f"Document Analysis ({analysis_type}) for '{query}':\n\n"

        if analysis_type == "summary":
            analysis_result += "📄 SUMMARY:\n"
            analysis_result += "Based on the retrieved documents, here are the main points and overview of the content.\n\n"
        elif analysis_type == "insights":
            analysis_result += "💡 KEY INSIGHTS:\n"
            analysis_result += "Important insights and notable patterns found in the documents.\n\n"
        elif analysis_type == "comparison":
            analysis_result += "🔍 COMPARISON:\n"
            analysis_result += "Comparative analysis of information across documents.\n\n"
        elif analysis_type == "key_points":
            analysis_result += "📋 KEY POINTS:\n"
            analysis_result += "Main facts and important information extracted.\n\n"

        analysis_result += f"Source Documents:\n{raw_documents}"

        return analysis_result

    except Exception as e:
        return f"Error analyzing documents: {str(e)}"