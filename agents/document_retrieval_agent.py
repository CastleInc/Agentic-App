from schemas.tool_schemas import DocumentRetrievalArgs
from pymongo import MongoClient
from qdrant_client import QdrantClient
from langchain_community.embeddings import SentenceTransformerEmbeddings
import os


def run_document_retrieval(query: str, file_type: str = None, limit: int = 5) -> str:
    """
    Retrieve relevant documents from the knowledge base using vector similarity search.

    Args:
        query: Search query string
        file_type: Optional filter by file type (pdf, text, image)
        limit: Maximum number of results to return

    Returns:
        Formatted string with retrieved document chunks and metadata
    """
    try:
        # Initialize connections
        mongo_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
        qdrant_client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
        embedding_model = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

        # Generate query embedding
        query_vector = embedding_model.embed_query(query)

        # Search Qdrant for similar vectors
        search_filter = None
        if file_type:
            search_filter = {"must": [{"key": "file_type", "match": {"value": file_type}}]}

        search_results = qdrant_client.search(
            collection_name="genai_kb",
            query_vector=query_vector,
            limit=limit,
            query_filter=search_filter
        )

        # Get detailed content from MongoDB
        db = mongo_client["genai_kb"]
        kb_collection = db["knowledge_base"]

        results = []
        for result in search_results:
            doc_id = result.id
            score = result.score

            # Get full document from MongoDB
            doc = kb_collection.find_one({"doc_id": doc_id})
            if doc:
                results.append({
                    "content": doc["content"][:500] + "..." if len(doc["content"]) > 500 else doc["content"],
                    "source": doc["source"],
                    "file_type": doc["file_type"],
                    "similarity_score": round(score, 3)
                })

        if not results:
            return f"No relevant documents found for query: '{query}'"

        # Format results
        formatted_results = f"Found {len(results)} relevant documents for '{query}':\n\n"
        for i, result in enumerate(results, 1):
            formatted_results += f"{i}. Source: {result['source']} ({result['file_type']})\n"
            formatted_results += f"   Similarity: {result['similarity_score']}\n"
            formatted_results += f"   Content: {result['content']}\n\n"

        return formatted_results

    except Exception as e:
        return f"Error retrieving documents: {str(e)}"