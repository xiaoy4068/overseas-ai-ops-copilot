# brief.py — 功能2：内容brief生成（X帖子草稿 + TikTok脚本提纲）
# 用法：python brief.py "一个AI工具新功能或话题"
import sys, requests, chromadb

EMBED_URL = "http://localhost:11434/api/embeddings"
CHAT_URL = "http://localhost:11434/api/chat"

topic = sys.argv[1] if len(sys.argv) > 1 else "Codex AGENTS.md"

r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "prompt": topic}, timeout=60)
r.raise_for_status()
qvec = r.json()["embedding"]

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("ops_kb")
res = col.query(query_embeddings=[qvec], n_results=4)
context = "\n\n---\n\n".join(res["documents"][0])

prompt = f"""You are Xiaoy, a Chinese university student who tests AI tools and posts honest reviews on X (@xiaoyros) and TikTok.
Based ONLY on the source texts below (official docs + your own past posts, so the voice matches yours), create a content brief about: {topic}

Output exactly in this format:
[X post draft]
(one post, under 260 characters, honest first-person voice, no hype, end with a question to invite replies)

[TikTok 30s script outline]
Hook (0-3s): ...
Demo (3-20s): ...
Verdict (20-30s): ...

[Sources]
(list the source links from the texts you used)

Rules: do not invent features, prices, or numbers not in the sources. If sources are thin, say so in the brief.
IMPORTANT: Write the X post draft and the TikTok script in ENGLISH only, even though some source texts are in Chinese. No Chinese characters in the output except none at all.

Source texts:
{context}

Brief:"""

r = requests.post(CHAT_URL, json={
    "model": "qwen2.5:7b",
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
}, timeout=240)
r.raise_for_status()
print(f"话题：{topic}\n")
print(r.json()["message"]["content"])
