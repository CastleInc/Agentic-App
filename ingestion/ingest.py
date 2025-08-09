from parser import parse_pdf, parse_image, parse_text
from embeddings import generate_embedding
from storage import store_kb

def ingest_document(file_path, source, file_type):
    if file_type == "pdf":
        content = parse_pdf(file_path)
    elif file_type == "image":
        content = parse_image(file_path)
    elif file_type == "text":
        content = parse_text(file_path)
    else:
        raise ValueError("Unsupported file type")

    embedding = generate_embedding(content)
    doc_id = store_kb(content, embedding, source, file_type)

    return {"status": "ingested", "doc_id": doc_id}
