# faq_reply.py — 功能1：FAQ回复生成（可直接发的英文回复+引用）
# 用法：python faq_reply.py "用户的问题"
import sys, requests, chromadb

EMBED_URL = "http://localhost:11434/api/embeddings"
CHAT_URL = "http://localhost:11434/api/chat"

q = sys.argv[1] if len(sys.argv) > 1 else "Does Codex work on Windows?"

r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "prompt": q}, timeout=60)
r.raise_for_status()
qvec = r.json()["embedding"]

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("ops_kb")
res = col.query(query_embeddings=[qvec], n_results=3)
context = "\n\n---\n\n".join(res["documents"][0])

prompt = f"""You are Xiaoy, a Chinese university student who tests AI tools and posts honest reviews on X (@xiaoyros).
A follower asked you a question. Write a reply you could post directly.

Rules:
- Use ONLY facts from the source texts below. If the sources don't cover it, reply: "Good question — I haven't tested that part yet, so I don't want to guess. I'll try it and post an update."
- Do not invent facts, prices, or links.
- Tone: honest, friendly, first-person, no hype. Under 240 characters if possible (X reply length).
- After the reply, on a new line write "Sources:" plus the source links you used (for your own check, not to post).

Source texts:
{context}

Follower's question: {q}
Your reply:"""

r = requests.post(CHAT_URL, json={
    "model": "qwen2.5:7b",
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
}, timeout=180)
r.raise_for_status()
print(f"用户问题：{q}\n")
print(r.json()["message"]["content"])
