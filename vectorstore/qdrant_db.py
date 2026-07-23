from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

client = QdrantClient(url="http://localhost:6333")

COLLECTION_NAME = "knowledge_base"

# First time create
if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=384,              # all-MiniLM-L6-v2 embedding size
            distance=Distance.COSINE
        )
    )

# Then always use existing collection
vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embedding_model,
    collection_name=COLLECTION_NAME,
    url="http://localhost:6333"
)

def save_embeddings(chunks, metadata):

    metadatas = [metadata.copy() for _ in chunks]

    vector_store.add_texts(
        texts=chunks,
        metadatas=metadatas
    )
    
def search(query, k=5):

    results = vector_store.similarity_search_with_score(
        query=query,
        k=k
    )

    return results