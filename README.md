# 📄 SAP Annual Report Q&A (RAG)

Ask questions about SAP's 327-page Integrated Report 2025 and get answers taken **only from the report**, with **page citations** you can check.

![App screenshot](assets/demo.png)

Built from scratch in Python: PDF parsing, chunking, embeddings, a vector database (ChromaDB) and the Anthropic Claude API. No RAG framework, so every step is visible in the code.

## How it works

**Indexing (once):** Load PDF → clean → chunk → embed → store in ChromaDB

**Answering (every question):** retrieve the 12 closest chunks → Claude answers only from them, citing pages

| File | Role |
| --- | --- |
| `ingest.py` | Loads the PDF, removes the navigation menu repeated on every page, splits pages into overlapping chunks with a context header |
| `build_index.py` | Embeds the 1,055 chunks and stores them with their page numbers |
| `search.py` | Semantic search: finds the chunks closest in meaning to a question |
| `answer.py` | Sends the best chunks to Claude with strict rules: use only the excerpts, cite pages, never guess |
| `eval.py` | Retrieval evaluation: does the right page appear in the top 12? |
| `app.py` | Streamlit chat app with sources, match label, model choice and chat export |

## Results

- **Retrieval hit rate @ 12: 100 % on 5 test questions** (`eval.py`). The test set is small; expanding it is the next step.
- **No hallucination on out-of-scope questions:** asked about the CEO's favourite food, the system answers *"The report excerpts I found don't answer this."*
- Example: *"SAP's operating profit was €9,617 million in 2025, up from €4,665 million in 2024 [p. 211]. The improvement was partly driven by lower restructuring expenses [p. 62]."*

## Design decisions

- **Context headers on chunks:** table chunks lost their unit (€ millions) and year columns when split. Each chunk now starts with the document, page and page heading.
- **k = 12:** the income statement (page 211) ranked #11 for "operating profit". k = 6 missed it, k = 12 finds it. More chunks raise recall but also cost.
- **Conservative match label:** the app shows whether the report had a strong, partial or weak match for the question. In finance, false confidence costs more than an extra check.
- **Evaluation integrity:** one test first failed. Checking the PDF showed earnings per share is also reported on page 251 (note C.6), so the test's expected pages were corrected, after verification only.

## Known limitations and next steps

- Tables rank lower than prose with a small embedding model → **hybrid search** (keyword + semantic)
- Headers on text pages are the first lines, not real section titles
- Only 5 evaluation questions → expand to 30+
- One report → multiple DAX companies and years

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env               # add your Anthropic API key
mkdir -p data                      # save SAP's Integrated Report 2025 (PDF, from SAP's investor relations site) as data/sap_2025.pdf
python build_index.py              # one-time: embed and store the report
python -m streamlit run app.py
```

## What I learned


- **Most RAG failures are retrieval failures.** When the answer was wrong, the model wasn't the problem: the right page (the income statement) simply wasn't found. Measuring retrieval separately showed it ranked #11, which led to raising k from 6 to 12.
- **Chunking decides what the model can understand.** Splitting a table cut off its unit and year columns, so a chunk showed "7,326 3,150 3,600" without saying what it meant. Adding a context header to every chunk fixed it.
- **Real documents are messy.** The PDF was encrypted, repeated a navigation menu on every page, and tables lost their layout. Cleaning the data was as important as the AI part.
- **Evaluate with integrity.** A failing test turned out to be wrong, not the system: earnings per share also appear on page 251. I corrected the test only after checking the PDF myself.
- **In finance, honesty beats confidence.** The system must say "I don't know" rather than guess. Strict prompt rules, page citations and a conservative match label make answers checkable.

*Not investment advice. Data: SAP Integrated Report 2025.*
