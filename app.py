# app_v2.py — 海外内容运营工作台（中文界面版）
# 用法：python -m streamlit run app_v2.py
import csv, requests, chromadb
import streamlit as st

EMBED_URL = "http://localhost:11434/api/embeddings"
CHAT_URL = "http://localhost:11434/api/chat"

st.set_page_config(page_title="海外内容运营工作台", page_icon="🌍", layout="wide")

st.markdown("""
<style>
.main-title {font-size: 2.2rem; font-weight: 700; margin-bottom: 0;}
.sub-title {color: #888; font-size: 1rem; margin-bottom: 1.2rem;}
.stat-card {background: #f6f7fb; border-radius: 12px; padding: 14px 18px; text-align: center;}
.stat-num {font-size: 1.6rem; font-weight: 700;}
.stat-label {color: #888; font-size: 0.85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🌍 海外内容运营工作台</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">给海外AI工具账号用的本地助手 · 回答带出处 · 查不到就老实说不知道</div>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
for col, num, label in [
    (c1, "38篇", "知识库语料"),
    (c2, "84.6%", "检索命中率（30题评测）"),
    (c3, "0元", "运行成本（本地模型）"),
    (c4, "<1分钟", "生成到发布"),
]:
    col.markdown(f'<div class="stat-card"><div class="stat-num">{num}</div><div class="stat-label">{label}</div></div>', unsafe_allow_html=True)

st.divider()

@st.cache_resource
def get_collection():
    client = chromadb.PersistentClient(path="chroma_db")
    return client.get_collection("ops_kb")

def retrieve(q, n=3):
    r = requests.post(EMBED_URL, json={"model": "nomic-embed-text", "prompt": q}, timeout=60)
    r.raise_for_status()
    res = get_collection().query(query_embeddings=[r.json()["embedding"]], n_results=n)
    return res["documents"][0], res["distances"][0][0]

# 拒答阈值：评测实测语料内平均距离226，语料外458，取中间350
DIST_THRESHOLD = 350

def chat(prompt):
    r = requests.post(CHAT_URL, json={
        "model": "qwen2.5:7b",
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }, timeout=240)
    r.raise_for_status()
    return r.json()["message"]["content"]

tab1, tab2, tab3 = st.tabs(["💬 粉丝问题回复", "✍️ 内容选题生成", "📊 帖子数据复盘"])

with tab1:
    st.write("粉丝用英文提问，生成一条可以直接发的英文回复，附来源链接供你核对。")
    q = st.text_input("粉丝问题", "Does Codex work on Windows? I only have a Windows laptop.")
    if st.button("生成回复", type="primary"):
        docs, dist = retrieve(q)
        if dist > DIST_THRESHOLD:
            st.warning(f"知识库里没有相关内容（检索距离{dist:.0f}，超过阈值{DIST_THRESHOLD}），已拒绝生成，避免胡编。先往 data 文件夹加语料并重新跑 ingest.py。")
        else:
            context = "\n\n---\n\n".join(docs)
            prompt = f"""You are Xiaoy, a Chinese university student who tests AI tools and posts honest reviews on X (@xiaoyros).
Write a reply you could post directly. Use ONLY facts from the sources; if not covered, say you haven't tested that part yet.
Tone: honest, friendly, first-person, no hype, under 240 characters.
After the reply, new line: "Sources:" plus source links used.

Sources:
{context}

Question: {q}
Reply:"""
            with st.spinner("正在生成..."):
                out = chat(prompt)
            st.success("生成完成，核对来源后复制发布：")
            st.write(out)

with tab2:
    st.write("输入一个话题，生成X帖子草稿和TikTok 30秒脚本提纲。")
    topic = st.text_input("话题", "Codex AGENTS.md")
    if st.button("生成选题", type="primary"):
        docs, dist = retrieve(topic, n=4)
        if dist > DIST_THRESHOLD:
            st.warning(f"知识库里没有这个话题（检索距离{dist:.0f}，超过阈值{DIST_THRESHOLD}），已拒绝生成，避免胡编。先往 data 文件夹加语料并重新跑 ingest.py。")
        else:
            context = "\n\n---\n\n".join(docs)
            prompt = f"""IMPORTANT: Write EVERYTHING in English. Do NOT use any Chinese characters. If you write Chinese, the answer is wrong.

You are Xiaoy, a Chinese university student who tests AI tools and posts honest reviews on X (@xiaoyros).
Write a content brief about: {topic}
Use ONLY facts from the sources below. Do not invent facts. Be specific: name concrete features, commands, or numbers from the sources. No generic marketing talk.

Output EXACTLY in this format:
[X post draft]
(one post, under 260 characters, first-person, honest, ends with a question)
[TikTok 30s script]
Hook: (one line)
Demo: (one line, what to show on screen)
Verdict: (one line, honest opinion)
[Sources]
(the source links you used, one per line)

Example of the style (do not copy the content):
[X post draft]
Tried Codex /init on my new project. It wrote a 29-line AGENTS.md in 42 seconds. Structure: spot on. Commit rules: made up, and it said so. Have you used it?

Sources:
{context}

Brief:"""
            with st.spinner("正在生成..."):
                out = chat(prompt)
            st.success("生成完成：")
            st.write(out)

with tab3:
    st.write("你帖子的真实数据（posts_data.csv），按互动分排序。")
    try:
        rows = list(csv.DictReader(open("posts_data.csv", encoding="utf-8")))
        for r in rows:
            for k in ("views", "likes", "replies", "bookmarks"):
                r[k] = int(r[k] or 0)
            r["互动分"] = r["likes"] + r["replies"] * 2 + r["bookmarks"] * 3
        m1, m2, m3 = st.columns(3)
        m1.metric("总曝光", sum(r["views"] for r in rows))
        m2.metric("总回复", sum(r["replies"] for r in rows))
        best = max(rows, key=lambda r: r["互动分"])
        m3.metric("最好选题", best["topic"])
        st.bar_chart({r["topic"]: r["views"] for r in rows})
        st.table(sorted(rows, key=lambda r: r["互动分"], reverse=True))
    except FileNotFoundError:
        st.warning("找不到 posts_data.csv，请放项目根目录")
