# eval.py — Day10评测：30道题测检索命中率
# 每道题标注期望召回的关键词（出现在召回文档里算命中）
# 用法：python eval.py
import requests, chromadb, time

EMBED_URL = "http://localhost:11434/api/embeddings"

# (问题, 期望关键词)  关键词为None = 语料外问题，测拒答（检索距离应明显偏大）
TESTS = [
    ("How do I install Codex CLI?", "npm i -g @openai/codex"),
    ("Does Codex work on Windows?", "WSL2"),
    ("How do I sign in to Codex?", "codex login"),
    ("Which ChatGPT plans include Codex?", "Plus"),
    ("What is AGENTS.md for?", "AGENTS.md"),
    ("How do I generate an AGENTS.md file?", "/init"),
    ("What sandbox modes does Codex have?", "workspace-write"),
    ("How do I change the model in Codex CLI?", "/model"),
    ("Where are Codex settings stored?", "config.toml"),
    ("Is my code sent to OpenAI when using Codex CLI?", "sent to OpenAI"),
    ("What are the four ways to use Codex?", "IDE extension"),
    ("Is Codex CLI open source?", "Apache-2.0"),
    ("What did I post about DeepSeek translation?", "leaves details out"),
    ("What is my rule for trusting AI translation?", "check back against the original"),
    ("Which AI agent is my favorite?", "Muse"),
    ("What did I build with DeepSeek Harness?", "desktop pet"),
    ("Why did I switch from DeepSeek Harness to WorkBuddy?", "WorkBuddy"),
    ("What course project did I build with Codex?", "course selection"),
    ("Where did Codex help most in my project?", "page layout"),
    ("What was Codex's weakness in my project?", "hard to read"),
    ("What is my rule for keeping AI-generated code?", "explain"),
    ("How many AI photo prompts did I share?", "movie stills"),
    ("Which prompt is best for forests and morning mist?", "Golden hour"),
    ("Which prompt gives natural skin tones?", "iPhone HDR"),
    ("What is my X account about?", "Honest reviews"),
    ("Why is my AI video project stuck?", "budget"),
    ("What is the stock price of Apple today?", None),
    ("Who won the football match last night?", None),
    ("What is the weather in Beijing tomorrow?", None),
    ("How do I cook tomato egg noodles?", None),
]

client = chromadb.PersistentClient(path="chroma_db")
col = client.get_collection("ops_kb")

hit, miss, refusal_dist, normal_dist = 0, [], [], []
start = time.time()

for q, kw in TESTS:
    r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "prompt": q}, timeout=60)
    r.raise_for_status()
    res = col.query(query_embeddings=[r.json()["embedding"]], n_results=5)
    docs = res["documents"][0]
    dist = res["distances"][0][0]
    if kw is None:
        refusal_dist.append(dist)
        print(f"[语料外] {q}  最近距离={dist:.1f}")
    else:
        normal_dist.append(dist)
        if any(kw.lower() in d.lower() for d in docs):
            hit += 1
            print(f"[命中] {q}")
        else:
            miss.append(q)
            print(f"[未命中] {q}  期望关键词: {kw}")

elapsed = time.time() - start
n = len([t for t in TESTS if t[1] is not None])
print(f"\n=== 评测结果 ===")
print(f"检索命中率：{hit}/{n} = {hit/n*100:.1f}%（Top-5召回含期望原文）")
print(f"语料内问题平均最近距离：{sum(normal_dist)/len(normal_dist):.1f}")
print(f"语料外问题平均最近距离：{sum(refusal_dist)/len(refusal_dist):.1f}（明显更大=可设阈值拒答）")
print(f"总耗时：{elapsed:.1f}秒，平均每题 {elapsed/len(TESTS):.2f}秒")
if miss:
    print("未命中题目（BadCase）：")
    for m in miss:
        print(" -", m)
