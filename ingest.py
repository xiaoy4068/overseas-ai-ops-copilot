# ingest.py v3 — 切分、向量化存入 Chroma（兼容各种编码和标题格式）
import os, glob, re, time, requests, chromadb

OLLAMA = "http://localhost:11434/api/embeddings"
MODEL = "nomic-embed-text"

def embed(text):
    text = text[:2000]
    for attempt in range(3):
        try:
            r = requests.post(OLLAMA, json={"model": MODEL, "prompt": text}, timeout=60)
            r.raise_for_status()
            return r.json()["embedding"]
        except Exception as e:
            print(f"  重试{attempt+1}: {e}")
            time.sleep(2)
    return None

def read_text(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "utf-16", "gbk"):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode("utf-8", errors="ignore")

def split_docs(path):
    text = read_text(path)
    # 按 ## 标题切；如果没有标题，按 来源： 切
    parts = re.split(r"\n(?=##\s)", text)
    if len(parts) < 3:
        parts = re.split(r"\n(?=来源[：:])", text)
    return [p.strip() for p in parts if len(p.strip()) > 20]

client = chromadb.PersistentClient(path="chroma_db")
try:
    client.delete_collection("ops_kb")
except Exception:
    pass
col = client.create_collection("ops_kb")

total, failed = 0, []
for path in sorted(glob.glob("data/*.md")):
    docs = split_docs(path)
    ok = 0
    for i, doc in enumerate(docs):
        vec = embed(doc)
        if vec is None:
            failed.append(f"{os.path.basename(path)}-{i}")
            continue
        col.add(ids=[f"{os.path.basename(path)}-{i}"], embeddings=[vec],
                documents=[doc], metadatas=[{"source_file": os.path.basename(path)}])
        ok += 1
    total += ok
    print(f"{path}: {ok}/{len(docs)} 篇入库")

print(f"\n完成：共 {total} 篇入库，失败 {len(failed)} 篇")
