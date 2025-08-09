from schemas.tool_schemas import ContentClassificationArgs
from pymongo import MongoClient
from collections import Counter
import os


def run_content_classification(classification_type: str = "by_topic") -> str:
    """
    Classify and categorize content in the knowledge base.

    Args:
        classification_type: Type of classification (by_topic, by_source, by_type, statistics)

    Returns:
        Classification results and content organization
    """
    try:
        mongo_client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
        db = mongo_client["genai_kb"]
        kb_collection = db["knowledge_base"]

        if classification_type == "by_type":
            # Classify by file type
            pipeline = [
                {"$group": {"_id": "$file_type", "count": {"$sum": 1}, "sources": {"$addToSet": "$source"}}},
                {"$sort": {"count": -1}}
            ]
            results = list(kb_collection.aggregate(pipeline))

            classification = "📊 CONTENT CLASSIFICATION BY FILE TYPE:\n\n"
            for result in results:
                file_type = result["_id"]
                count = result["count"]
                sources = result["sources"]
                classification += f"📁 {file_type.upper()}: {count} documents\n"
                classification += f"   Sources: {', '.join(sources[:5])}"
                if len(sources) > 5:
                    classification += f" and {len(sources) - 5} more..."
                classification += "\n\n"

        elif classification_type == "by_source":
            # Classify by source file
            pipeline = [
                {"$group": {"_id": "$source", "count": {"$sum": 1}, "file_type": {"$first": "$file_type"}}},
                {"$sort": {"count": -1}}
            ]
            results = list(kb_collection.aggregate(pipeline))

            classification = "📊 CONTENT CLASSIFICATION BY SOURCE:\n\n"
            for result in results:
                source = result["_id"]
                count = result["count"]
                file_type = result["file_type"]
                classification += f"📄 {source} ({file_type}): {count} chunks\n"

        elif classification_type == "statistics":
            # General statistics
            total_docs = kb_collection.count_documents({})
            file_type_stats = list(kb_collection.aggregate([
                {"$group": {"_id": "$file_type", "count": {"$sum": 1}}}
            ]))
            unique_sources = len(kb_collection.distinct("source"))

            classification = "KNOWLEDGE BASE STATISTICS:\n\n"
            classification += f"Total document chunks: {total_docs}\n"
            classification += f" Unique sources: {unique_sources}\n"
            classification += f" File type distribution:\n"
            for stat in file_type_stats:
                classification += f"   • {stat['_id']}: {stat['count']} chunks\n"

        else:  # by_topic (simplified version)
            # Simple topic classification based on common words
            classification = "🏷️ CONTENT CLASSIFICATION BY TOPIC:\n\n"
            classification += "Note: Advanced topic classification requires additional NLP processing.\n"
            classification += "Current implementation shows file type and source distribution.\n\n"

            # Show file types as a proxy for topics
            file_types = kb_collection.distinct("file_type")
            for ft in file_types:
                sources = kb_collection.distinct("source", {"file_type": ft})
                classification += f"📂 {ft.upper()} content ({len(sources)} sources):\n"
                for source in sources[:10]:
                    classification += f"   • {source}\n"
                if len(sources) > 10:
                    classification += f"   • ... and {len(sources) - 10} more\n"
                classification += "\n"

        return classification

    except Exception as e:
        return f"Error classifying content: {str(e)}"