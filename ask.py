# ask.py — RAG问答：检索原文 -> 本地模型回答 -> 强制带引用
# 用法：python ask.py "你的问题"
import sys, requests, chromadb

EMBED_URL = "http://localhost:11434/api/embeddings"
CHAT_URL = "http://localhost:11434/api/chat"

q = sys.argv[1] if len(sys.argv) > 1 else "How do I install Codex?"

# 1. 检索最相关的3篇
r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "prompt": q}, timeout=60)
r.raise_for_status()
qvec = r.json()["embedding"]

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("ops_kb")
res = col.query(query_embeddings=[qvec], n_results=3)
docs = res["documents"][0]

context = "\n\n---\n\n".join(docs)

# 2. 让本地模型只根据原文回答，带引用，查不到说不知道
prompt = f"""You are a helpful assistant. Answer the question ONLY using the source texts below.
Rules:
- If the sources do not contain the answer, say exactly: I don't know based on my sources.
- Do not invent facts, links, or numbers.
- End your answer with "Sources:" and list the source links from the texts you used.
- Keep the answer short and in English.

Source texts:
{context}

Question: {q}
Answer:"""

r = requests.post(CHAT_URL, json={
    "model": "qwen2.5:7b",
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
}, timeout=180)
r.raise_for_status()
print(f"问题：{q}\n")
print(r.json()["message"]["content"])
