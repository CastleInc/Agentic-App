from schemas.tool_schemas import CitationArgs
from pymongo import MongoClient
import os


def run_citation(content_query: str, citation_style: str = "apa") -> str:
    """
    Provide citations and source references for retrieved information.

    Args:
        content_query: Query to find content that needs citation
        citation_style: Citation format (apa, mla, chicago)

    Returns:
        Formatted citations for the sources
    """
    try:
        # Get document sources
        from agents.document_retrieval_agent import run_document_retrieval
        retrieved_docs = run_document_retrieval(content_query, limit=5)

        if "No relevant documents found" in retrieved_docs:
            return f"No sources found to cite for: '{content_query}'"

        # Get source details from MongoDB
        mongo_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
        db = mongo_client["genai_kb"]
        kb_collection = db["knowledge_base"]

        # Extract unique sources
        sources = set()
        cursor = kb_collection.find({}, {"source": 1, "file_type": 1})
        for doc in cursor:
            sources.add((doc["source"], doc["file_type"]))

        # Format citations based on style
        citations = f"📚 CITATIONS ({citation_style.upper()} Style) for '{content_query}':\n\n"

        citation_count = 1
        for source, file_type in sorted(sources):
            if citation_style.lower() == "apa":
                citation = f"{citation_count}. {source} ({file_type.upper()} document). Retrieved from Knowledge Base."
            elif citation_style.lower() == "mla":
                citation = f"{citation_count}. \"{source}.\" Knowledge Base, {file_type.upper()} format."
            elif citation_style.lower() == "chicago":
                citation = f"{citation_count}. {source}. Knowledge Base. {file_type.upper()} document."
            else:
                citation = f"{citation_count}. Source: {source} (Type: {file_type})"

            citations += citation + "\n"
            citation_count += 1

        citations += f"\n📝 Note: These citations reference documents in your local knowledge base."

        return citations

    except Exception as e:
        return f"Error generating citations: {str(e)}"