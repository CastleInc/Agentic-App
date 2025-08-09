from db.crud import save_kb_doc
from db.models import KnowledgeDoc
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct
import uuid
import os

qdrant_client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))


def store_kb(content, embedding, source, file_type):
    doc_id = str(uuid.uuid4())

    # Store raw doc in MongoDB
    doc = KnowledgeDoc(
        doc_id=doc_id,
        content=content,
        source=source
    )
    save_kb_doc(doc)

    # Store embedding in Qdrant
    qdrant_client.upsert(
        collection_name="genai_kb",
        points=[
            PointStruct(id=doc_id, vector=embedding, payload={"source": source, "file_type": file_type})
        ]
    )

    return doc_id
