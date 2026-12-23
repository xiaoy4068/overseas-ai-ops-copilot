# Overseas AI Content Ops Copilot

A local RAG workbench I built to run my own X account, [@xiaoyros](https://x.com/xiaoyros),
where I post honest, first-person tests of AI tools in English.

It answers only from sources I actually have — my own published posts and official
product documentation — cites those sources, and says it does not know when the
corpus does not cover a question. No invented facts, links, or numbers.

## What it does

Three tools in one Streamlit page (`app.py`):

1. **FAQ reply** — paste a follower's English question, get a reply I can post
   directly, with the source links it used.
2. **Content brief** — give it a topic, get an X post draft plus a TikTok script
   outline, grounded in my past posts so the voice stays mine.
3. **Data review** — reads `posts_data.csv` (real views / likes / replies from my
   account) and ranks topics by engagement.

Each tool also runs from the command line: `faq_reply.py`, `brief.py`, `review.py`,
plus `ask.py` for cited Q&A and `search.py` for raw retrieval.

## How it works

- **Corpus (38 documents):** 26 of my published @xiaoyros posts, copied verbatim,
  plus Codex FAQ notes summarised from official documentation, each keeping its
  source link.
- **Retrieval:** documents are embedded locally with Ollama `nomic-embed-text`
  and stored in Chroma (`ingest.py`); queries retrieve the top-3 chunks.
- **Generation:** Ollama `qwen2.5:7b`, running entirely on my laptop
  (RTX 4060 Laptop, 8 GB VRAM). Zero API cost, nothing leaves the machine.
- **Guardrails in the prompt:** answer only from the retrieved sources, end with
  `Sources:`, and reply "I don't know based on my sources" when they do not cover it.

## Evaluation (measured 2026-12-23)

I wrote a 30-question test set (`eval.py`): 26 questions the corpus should answer
(each labelled with the document it must retrieve) and 4 questions outside the corpus.

| Metric | Result |
|---|---|
| Retrieval hit rate, Top-3 | **84.6% (22/26)** |
| Retrieval hit rate, Top-5 | 84.6% (22/26) — no gain |
| Mean retrieval distance, in-corpus questions | 226 |
| Mean retrieval distance, out-of-corpus questions | 458 |

What I learned from the 4 misses: they were not a recall-count problem. Two of my
own posts ("what Codex helps me most with" vs "Codex's weaknesses") are semantically
very close and keep retrieving each other. Raising Top-3 to Top-5 changed nothing,
so the fix is corpus distinguishability — clearer titles / metadata — not more chunks.
The roughly 2x distance gap between in- and out-of-corpus questions gives the
refusal rule an empirical basis instead of a guessed threshold.

## Real use

- 2026-12-23: generated a brief for "Codex AGENTS.md", edited in my real test data
  (29-line AGENTS.md written by `codex /init` in 42 seconds), and posted it:
  https://x.com/Xiaoyros/status/2135630312734687403 — generation to published in
  under a minute.
- Data review of my 6 post threads (138 total views at the time): posts about my
  own experience (building a course-selection system with Codex; a DeepSeek
  translation pitfall) outperformed plain tool introductions. Small numbers, but
  the direction is consistent, so that is what I post more of.

## Run it

```powershell
# 1. Start Ollama and pull the two models (once)
ollama pull nomic-embed-text
ollama pull qwen2.5:7b

# 2. Build the vector store from data/
python ingest.py

# 3. Open the workbench
python -m streamlit run app.py
# or use the CLI tools:
python ask.py "How do I install Codex?"
python faq_reply.py "Does Codex work on Windows?"
python brief.py "Codex AGENTS.md"
python review.py
python eval.py
```

## Limitations

- Corpus is small (38 documents) and single-topic; hit rate will drop as it grows
  unless titles/metadata improve.
- A 7B local model writes decent short English but is not a frontier model;
  I still edit every draft before posting.
- Engagement data is entered manually from X; there is no API integration yet.

## Next

- Add metadata (topic / date / type) to each document and re-run the eval.
- Grow the corpus with each new post, so the workbench improves as the account does.
