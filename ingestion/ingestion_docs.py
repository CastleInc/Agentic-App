"""
Document Ingestion Module for GenAI Knowledge Base

This module handles the ingestion of various document types (PDFs, text files, images)
into a knowledge base system using MongoDB for metadata storage and Qdrant for vector storage.
"""

import os
from uuid import uuid4
from pymongo import MongoClient
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from PIL import Image
import pytesseract

# === Configuration ===
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
VECTOR_COLLECTION = "genai_kb"

BASE_DIR = os.path.abspath("KB_Docs")
PDF_DIR = os.path.join(BASE_DIR, "PDFs")
TEXT_DIR = os.path.join(BASE_DIR, "Text")
IMAGE_DIR = os.path.join(BASE_DIR, "Images")

def ensure_directories():
    """Create required directories if they don't exist."""
    directories = [BASE_DIR, PDF_DIR, TEXT_DIR, IMAGE_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Directory ready: {directory}")

def setup_services():
    """Initialize MongoDB and Qdrant connections with proper error handling."""
    try:
        # MongoDB setup
        print("🔗 Connecting to MongoDB...")
        mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        mongo_client.admin.command('ping')
        db = mongo_client["genai_kb"]
        kb_collection = db["knowledge_base"]
        print("✅ MongoDB connected")

        # Qdrant setup
        print("🔗 Setting up Qdrant...")
        embedding_model = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        qdrant_client = QdrantClient(url=QDRANT_URL)

        # Create collection if it doesn't exist
        try:
            qdrant_client.get_collection(VECTOR_COLLECTION)
            print(f"✅ Using existing collection: {VECTOR_COLLECTION}")
        except:
            print(f"📊 Creating new collection: {VECTOR_COLLECTION}")
            qdrant_client.create_collection(
                collection_name=VECTOR_COLLECTION,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )
            print(f"✅ Created collection: {VECTOR_COLLECTION}")

        qdrant = Qdrant(
            client=qdrant_client,
            collection_name=VECTOR_COLLECTION,
            embeddings=embedding_model,
        )

        return mongo_client, kb_collection, qdrant

    except Exception as e:
        print(f"❌ Service setup failed: {e}")
        print("💡 Make sure services are running:")
        print("   MongoDB: brew services start mongodb-community@7.0")
        print("   Qdrant: docker run -d --name qdrant -p 6333:6333 qdrant/qdrant")
        return None, None, None

def split_and_store(docs, source, file_type, kb_collection, qdrant):
    """Split documents into chunks and store in both MongoDB and Qdrant."""
    if not docs:
        return 0

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    stored_count = 0
    for chunk in chunks:
        doc_id = str(uuid4())

        try:
            # Store in MongoDB
            kb_collection.insert_one({
                "doc_id": doc_id,
                "content": chunk.page_content,
                "source": source,
                "file_type": file_type
            })

            # Store in Qdrant
            qdrant.add_texts([chunk.page_content], ids=[doc_id], metadatas=[{
                "source": source,
                "file_type": file_type
            }])

            stored_count += 1

        except Exception as e:
            print(f"❌ Storage failed for {source}: {e}")

    return stored_count

def ingest_pdfs(kb_collection, qdrant):
    """Process all PDF files."""
    if not os.path.exists(PDF_DIR) or not os.listdir(PDF_DIR):
        print(f"📂 No PDF files to process in {PDF_DIR}")
        return

    pdf_files = [f for f in os.listdir(PDF_DIR) if f.endswith(".pdf")]
    print(f"📄 Processing {len(pdf_files)} PDF files...")

    for filename in pdf_files:
        try:
            path = os.path.join(PDF_DIR, filename)
            loader = PyPDFLoader(path)
            docs = loader.load()
            count = split_and_store(docs, filename, "pdf", kb_collection, qdrant)
            print(f"[✓] Ingested PDF: {filename} ({count} chunks)")
        except Exception as e:
            print(f"[✗] Failed to process PDF {filename}: {e}")

def ingest_texts(kb_collection, qdrant):
    """Process all text files."""
    if not os.path.exists(TEXT_DIR) or not os.listdir(TEXT_DIR):
        print(f"📂 No text files to process in {TEXT_DIR}")
        return

    text_files = [f for f in os.listdir(TEXT_DIR) if f.endswith(".txt")]
    print(f"📝 Processing {len(text_files)} text files...")

    for filename in text_files:
        try:
            path = os.path.join(TEXT_DIR, filename)
            loader = TextLoader(path, encoding="utf-8")
            docs = loader.load()
            count = split_and_store(docs, filename, "text", kb_collection, qdrant)
            print(f"[✓] Ingested Text: {filename} ({count} chunks)")
        except Exception as e:
            print(f"[✗] Failed to process text {filename}: {e}")

def ingest_images(kb_collection, qdrant):
    """Process all image files using OCR."""
    if not os.path.exists(IMAGE_DIR) or not os.listdir(IMAGE_DIR):
        print(f"📂 No image files to process in {IMAGE_DIR}")
        return

    image_files = [f for f in os.listdir(IMAGE_DIR) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
    print(f"🖼️ Processing {len(image_files)} image files...")

    for filename in image_files:
        try:
            path = os.path.join(IMAGE_DIR, filename)
            img = Image.open(path)
            text = pytesseract.image_to_string(img)

            if text.strip():
                class SimpleDoc:
                    def __init__(self, content):
                        self.page_content = content

                docs = [SimpleDoc(text)]
                count = split_and_store(docs, filename, "image", kb_collection, qdrant)
                print(f"[✓] Ingested Image: {filename} ({count} chunks)")
            else:
                print(f"[✗] No readable text in: {filename}")
        except Exception as e:
            print(f"[✗] Failed to process image {filename}: {e}")

if __name__ == "__main__":
    print("🚀 Starting document ingestion...")

    # Ensure directories exist
    ensure_directories()

    # Create test file if no documents exist
    test_file = os.path.join(TEXT_DIR, "test.txt")
    if not os.path.exists(test_file):
        with open(test_file, 'w') as f:
            f.write("This is a test document for the GenAI knowledge base system. "
                   "It contains sample text for testing the ingestion process.")
        print(f"📝 Created test file: {test_file}")

    # Setup services
    mongo_client, kb_collection, qdrant = setup_services()

    # Check if all services are properly set up
    if mongo_client is None or kb_collection is None or qdrant is None:
        print("❌ Cannot proceed without required services")
        exit(1)

    # Process documents
    ingest_pdfs(kb_collection, qdrant)
    ingest_texts(kb_collection, qdrant)
    ingest_images(kb_collection, qdrant)

    print("✅ Document ingestion completed!")
    mongo_client.close()