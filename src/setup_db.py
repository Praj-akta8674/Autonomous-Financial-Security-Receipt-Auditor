import sqlite3
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_ollama import OllamaEmbeddings

def init_sqlite():
    conn = sqlite3.connect("data/transactions.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bank_ledger (
            id INTEGER PRIMARY KEY,
            date TEXT,
            merchant TEXT,
            amount REAL,
            status TEXT
        )
    """)
    sample_data = [
        (1, "2026-11-28", "Starbucks Coffee", 14.50, "UNVERIFIED"),
        (2, "2026-11-29", "Uber Trip", 42.00, "UNVERIFIED"),
        (3, "2026-11-30", "TechStore Hardware", 299.99, "UNVERIFIED")
    ]
    cursor.executemany("INSERT OR REPLACE INTO bank_ledger VALUES (?, ?, ?, ?, ?)", sample_data)
    conn.commit()
    conn.close()

def init_qdrant():
    client = QdrantClient(path="data/qdrant_policies")
    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    
    policies = [
        "Meals and coffee under $25 are auto-approved for client meetings.",
        "Ride-share expenses (Uber/Lyft) require a valid receipt and are capped at $60.",
        "Electronics or hardware over $200 require manager pre-approval and flag as HIGH_RISK."
    ]
    
    if client.collection_exists("expense_policies"):
        client.delete_collection("expense_policies")
        
    client.create_collection(
        collection_name="expense_policies",
        vectors_config=VectorParams(size=768, distance=Distance.COSINE),
    )
    
    points = [
        PointStruct(id=i, vector=embeddings.embed_query(text), payload={"rule": text})
        for i, text in enumerate(policies)
    ]
    client.upsert(collection_name="expense_policies", points=points)

if __name__ == "__main__":
    init_sqlite()
    init_qdrant()
    print("Lightweight Database and Qdrant Policy Store initialized!")
