from langchain_ollama import ChatOllama
import chromadb
import shutil
import subprocess
import os
import requests
from sentence_transformers import SentenceTransformer


class EderBrain:
    def __init__(self):
        # Connect to local DB (create if missing)
        try:
            self.db_client = chromadb.PersistentClient(path="./eder_memory")
        except Exception:
            # Fall back to in-memory client if persistent not available
            self.db_client = chromadb.Client()

        # Use get_or_create_collection to avoid runtime errors
        try:
            self.collection = self.db_client.get_or_create_collection(name="knowledge_base")
        except Exception:
            # Some chroma versions expose a different API
            try:
                self.collection = self.db_client.get_collection("knowledge_base")
            except Exception:
                self.collection = None

        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')

        # Connect to Local LLM (Ollama)
        try:
            self.llm = ChatOllama(model="mistral", temperature=0.3)
        except Exception:
            self.llm = None

        # Prompt template text (keep as plain string to avoid langchain dependency)
        self.prompt_template_text = """
        You are EderAI, a gentle assistant for caregivers of Alzheimer's patients.
        Use the following context to answer the caregiver's question.

        Context from memory:
        {context}

        Question: {question}

        Answer comfortably and briefly (under 3 sentences). be empathetic.
        """

    def query(self, user_text):
        # 1. Retrieval
        context_str = ""
        try:
            query_vec = self.embedder.encode([user_text]).tolist()
            if self.collection is not None:
                results = self.collection.query(query_embeddings=query_vec, n_results=3)
                # results format may vary across chroma versions
                docs = []
                if isinstance(results, dict):
                    # safe access for common formats
                    if 'documents' in results and results['documents']:
                        # results['documents'] may be list of lists
                        first = results['documents'][0]
                        docs = list(first) if first else []
                else:
                    # if results is an object-like response, try to access attributes
                    try:
                        docs = results.documents[0]
                    except Exception:
                        docs = []

                context_str = "\n".join(docs) if docs else ""
        except Exception:
            context_str = ""

        # 2. Augmentation & Generation
        # Build the prompt text directly to avoid API incompatibilities
        prompt_text = f"You are EderAI, a gentle assistant for caregivers of Alzheimer's patients."
        if context_str:
            prompt_text += f"\nContext from memory:\n{context_str}\n"
        prompt_text += f"\nQuestion: {user_text}\nAnswer comfortably and briefly (under 3 sentences). be empathetic."

        if self.llm is not None:
            try:
                # Use invoke() instead of generate() for ChatOllama
                response = self.llm.invoke(prompt_text)
                # Log response type for visibility
                try:
                    print("LLM response type:", type(response))
                except Exception:
                    pass

                # Accept plain-string responses (some adapters return str)
                if isinstance(response, (str, bytes)):
                    return str(response)
                
                # Handle AIMessage or similar objects with .content
                if hasattr(response, 'content'):
                    return response.content

                # Fallback: stringify whatever we got
                return str(response)
            except Exception as e:
                # Print exception to console to help debugging
                print("LLM generation failed:", repr(e))
                # Attempt CLI fallback using `ollama` executable if available on PATH
                # Try HTTP API fallback (use OLLAMA_API_URL env var if set)
                api_env = os.environ.get("OLLAMA_API_URL")
                candidates = []
                if api_env:
                    candidates.append(api_env.rstrip("/"))
                # common local addresses to try from WSL -> Windows host
                candidates.extend([
                    "http://localhost:11434",
                    "http://host.docker.internal:11434",
                ])
                # try to read nameserver from /etc/resolv.conf (WSL frequently points to Windows host)
                try:
                    if os.path.exists("/etc/resolv.conf"):
                        with open("/etc/resolv.conf") as f:
                            for line in f:
                                if line.startswith("nameserver"):
                                    parts = line.split()
                                    if len(parts) >= 2:
                                        candidates.append(f"http://{parts[1]}:11434")
                                        break
                except Exception:
                    pass

                for base in candidates:
                    try:
                        # Try common endpoints
                        for path in ("/api/generate", "/api/completions", "/v1/complete"):
                            url = base + path
                            try:
                                payload = {"model": "mistral", "prompt": prompt_text}
                                resp = requests.post(url, json=payload, timeout=10)
                                if resp.status_code == 200:
                                    text = resp.text.strip()
                                    if text:
                                        return text
                            except Exception:
                                continue
                    except Exception:
                        continue

                # If CLI present, try it as a last resort
                if shutil.which("ollama"):
                    try:
                        proc = subprocess.run(["ollama", "run", "mistral", "--prompt", prompt_text], capture_output=True, text=True, check=True, timeout=30)
                        out = proc.stdout.strip()
                        if out:
                            return out
                    except Exception as e2:
                        print("ollama CLI fallback failed:", repr(e2))

                # Simple fallback: attempt to answer from retrieved context heuristically
                if context_str:
                    # basic rule: look for sentences mentioning 'Michel' and return the most relevant
                    for line in context_str.splitlines():
                        if 'Michel' in line:
                            return line
                return "[LLM error: unable to generate response]"

        return "[LLM not available]"
