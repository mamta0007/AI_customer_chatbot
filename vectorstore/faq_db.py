from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from qdrant_client.models import PointStruct
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
client = QdrantClient(
    url="http://localhost:6333"
)

COLLECTION_NAME = "faq_collection"

if not client.collection_exists(COLLECTION_NAME):

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=384,
            distance=Distance.COSINE
        )
    )
    
faq_store = QdrantVectorStore.from_existing_collection(
    url="http://localhost:6333",
    collection_name=COLLECTION_NAME,
    embedding=embedding_model
)

def save_faq(question, answer, faq_id,category):

   vector = embedding_model.embed_query(question)
   client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=faq_id,
                    vector=vector,
                    payload={
                        "page_content": question,
                    "metadata": {
                        "faq_id": faq_id,
                        "question": question,
                        "answer": answer,
                        "category": category  }
                    }
                )
            ]
       
    )
    
def search_faq_vector(question):

    results = faq_store.similarity_search_with_score(
        query=question,
        k=1
    )

    return results