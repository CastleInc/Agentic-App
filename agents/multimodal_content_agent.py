from schemas.tool_schemas import MultiModalArgs
from agents.document_retrieval_agent import run_document_retrieval


def run_multimodal_content(query: str, content_preference: str = "any") -> str:
    """
    Handle different content types and route queries appropriately.

    Args:
        query: Search query
        content_preference: Preferred content type (pdf, text, image, any)

    Returns:
        Content from appropriate sources based on content type
    """
    try:
        content_strategies = {
            "pdf": "Searching PDF documents for detailed information...",
            "text": "Searching text files for direct content...",
            "image": "Searching OCR'd image content...",
            "any": "Searching all content types..."
        }

        strategy_msg = content_strategies.get(content_preference, content_strategies["any"])

        results = f"🔍 {strategy_msg}\n\n"

        if content_preference == "any":
            # Get results from all content types
            pdf_results = run_document_retrieval(query, "pdf", 2)
            text_results = run_document_retrieval(query, "text", 2)
            image_results = run_document_retrieval(query, "image", 2)

            results += "📄 PDF SOURCES:\n" + pdf_results + "\n"
            results += "📝 TEXT SOURCES:\n" + text_results + "\n"
            results += "🖼️ IMAGE SOURCES (OCR):\n" + image_results + "\n"
        else:
            # Get results from specific content type
            specific_results = run_document_retrieval(query, content_preference, 5)
            results += f"📋 {content_preference.upper()} RESULTS:\n" + specific_results

        return results

    except Exception as e:
        return f"Error processing multi-modal content: {str(e)}"