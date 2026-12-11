
import os
import re
import hashlib
from pathlib import Path

import chromadb
from google import genai
from dotenv import load_dotenv

from utils.document_processor import extract_text
from utils.text_chunker import chunk_text

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CHROMA_PATH = BASE_DIR / "knowledge_base" / "chroma_db"

CHROMA_PATH.mkdir(parents=True, exist_ok=True)

# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

# Initialize OpenAI
def get_gemini_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing")

    return genai.Client(api_key=api_key)

# Generate a valid collection name
def make_collection_name(name):

    slug = re.sub(
        r"[^a-zA-Z0-9_-]",
        "-",
        name.lower()
    )

    slug = slug.strip("-_")

    if len(slug) < 3:
        slug = "kb-" + slug

    return ("kb-" + slug)[:63]

# Create a knowledge base
def create_knowledge_base(name):

    name = name.strip()

    if not name:
        raise ValueError("Knowledge Base name cannot be empty")

    collection_name = make_collection_name(name)

    existing_names = {
        collection.name
        for collection in chroma_client.list_collections()
    }

    if collection_name in existing_names:
        raise ValueError(
            "A Knowledge Base with this name already exists "
            "or has a conflicting name."
        )

    chroma_client.create_collection(
        name=collection_name,
        metadata={
            "display_name": name,
            "hnsw:space": "cosine"
        }
    )

    return collection_name

# List knowledge bases
def list_knowledge_bases():

    collections = chroma_client.list_collections()

    knowledge_bases = []

    for collection in collections:

        name = (
            collection
            if isinstance(collection, str)
            else collection.name
        )

        details = chroma_client.get_collection(name=name)

        knowledge_bases.append({
            "collection_name": name,
            "display_name": (
                details.metadata.get("display_name", name)
                if details.metadata else name
            )
        })

    return knowledge_bases

# Generate embeddings in batches

def generate_embeddings(
    texts,
    task_type="RETRIEVAL_DOCUMENT"
):

    client = get_gemini_client()

    all_embeddings = []

    for start in range(0, len(texts), 100):

        batch = texts[start:start + 100]

        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=batch,
            config={
                "task_type": task_type
            }
        )

        all_embeddings.extend([
            item.values
            for item in response.embeddings
        ])

    return all_embeddings


# Process and store an uploaded document
def ingest_document(collection_name, file_name, file_bytes):

    # Extract document text
    pages = extract_text(file_bytes, file_name)

    # Split text into chunks
    chunks = []

    for page in pages:

        page_chunks = chunk_text(page["text"])

        for chunk in page_chunks:

            chunks.append({
                "text": chunk,
                "page": page["page"]
            })

    if not chunks:
        raise ValueError("No text chunks generated")

    texts = [item["text"] for item in chunks]

    # Generate embeddings
    embeddings = generate_embeddings(texts)

    # Generate document hash
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Generate unique chunk IDs
    ids = [
        f"{file_hash}_{index}"
        for index in range(len(chunks))
    ]

    # Prepare metadata
    metadatas = [
        {
            "source": file_name,
            "page": item["page"],
            "chunk_index": index,
            "file_hash": file_hash
        }
        for index, item in enumerate(chunks)
    ]

    # Get the selected knowledge base
    collection = chroma_client.get_collection(
        name=collection_name
    )

    # Replace an existing upload with the same filename
    # Only delete after extraction and embedding succeed.
    collection.delete(
        where={"source": file_name}
    )

    # Store chunks and embeddings
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)

# Retrieve uploaded document names
def get_uploaded_documents(collection_name):

    collection = chroma_client.get_collection(
        name=collection_name
    )

    result = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in result["metadatas"]:

        source = metadata["source"]

        documents[source] = documents.get(source, 0) + 1

    return documents



def semantic_search(collection_name, query, top_k=3):

    query_embedding = generate_embeddings(
        [query],
        task_type="RETRIEVAL_QUERY"
    )[0]

    collection = chroma_client.get_collection(
        name=collection_name
    )

    count = collection.count()

    if count == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, count),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_chunks = []

    for i, document in enumerate(results["documents"][0]):

        metadata = results["metadatas"][0][i]

        retrieved_chunks.append({
            "text": document,
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks
