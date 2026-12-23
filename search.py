# search.py — 提问检索：找最相关的3篇原文片段
# 用法：python search.py "你的问题"
import sys, requests, chromadb

OLLAMA = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"

q = sys.argv[1] if len(sys.argv) > 1 else "How do I install Codex?"
r = requests.post(OLLAMA, json={"model": MODEL, "prompt": q}, timeout=60)
r.raise_for_status()
qvec = r.json()["embedding"]

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("ops_kb")
res = col.query(query_embeddings=[qvec], n_results=3)

print(f"问题：{q}\n")
for i, (doc, meta, dist) in enumerate(zip(res["documents"][0], res["metadatas"][0], res["distances"][0]), 1):
    print(f"--- 召回{i}（来源文件：{meta['source_file']}，距离：{dist:.3f}，越小越相关）---")
    print(doc[:500])
    print()
