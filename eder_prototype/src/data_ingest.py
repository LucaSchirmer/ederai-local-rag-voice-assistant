import chromadb
from sentence_transformers import SentenceTransformer

# 1. Initialize Local Vector DB
client = chromadb.PersistentClient(path="./eder_memory")
collection = client.get_or_create_collection(name="knowledge_base")
embedder = SentenceTransformer('all-MiniLM-L6-v2') # Small, fast embedding model

# 2. Mock Data (Simulating the two corpora)
documents = [
    # Generic Corpus (Medical/Best Practices)
    "If the patient refuses to eat, do not force them. Propose a favorite snack instead.",
    "Use short sentences. Avoid open-ended questions like 'What do you want?'.",
    "To calm anxiety, play familiar music from their youth.",
    
    # Personal Corpus (User-specific data - Encrypted in prod, plain here)
    "Michel loves chocolate eclairs.",
    "Michel worked as a carpenter for 40 years.",
    "Michel's daughter is named Sarah.",
    "Michel gets anxious around 6 PM (Sundowning)."
]
ids = [f"doc_{i}" for i in range(len(documents))]

# 3. Embed and Store
print("Ingesting knowledge...")
embeddings = embedder.encode(documents).tolist()
collection.add(documents=documents, embeddings=embeddings, ids=ids)
print("Knowledge base updated locally.")
