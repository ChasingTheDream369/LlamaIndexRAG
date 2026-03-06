# LLamaIndex RAG

A document Q&A pipeline that handles PDFs with text, images, and tables. PDFs are parsed with layout-aware extraction, visuals are captioned by a vision model, and everything is stored in a persistent FAISS index. Queries use hybrid retrieval (vector + BM25 with RRF) and return answers alongside the source image paths.

---

## How it works

**Ingest**
1. `UnstructuredReader` runs `partition_pdf` with `hi_res` strategy — extracts text chunks and isolates image/table blocks per page, preserving section and page metadata on every node.
2. Each `ImageNode` is sent to GPT-4o Vision, which generates a searchable text caption. The raw image is saved to `data/extracted_images/` so it can be served later.
3. All nodes (text chunks + image captions) are embedded with `text-embedding-3-small` and stored in a persistent FAISS `IndexFlatL2`.

**Query**
1. `QueryFusionRetriever` runs FAISS vector search and BM25 keyword search in parallel, then fuses the results with Reciprocal Rank Fusion (RRF).
2. Retrieved context — including `[IMAGE]`-tagged captions and their on-disk paths — is passed to `TreeSummarize` with a multimodal-aware system prompt.
3. Response includes `answer`, `sources` (file + page), and `images` (paths to any visuals referenced in the answer).

---

## Project structure

```
.
├── main.py            # CLI entrypoint
├── pipeline.py        # Ingest and query logic
├── config.py          # Paths and model settings
├── requirements.txt
└── data/
    ├── pdfs/          # Drop PDFs here before ingesting
    ├── storage/       # FAISS index + LlamaIndex docstore (auto-created)
    └── extracted_images/  # Saved image blocks from PDFs (auto-created)
```

---

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...
```

---

## Usage

```bash
# Parse PDFs and build the index
python main.py ingest

# Ask a question
python main.py query "What does the revenue chart show for Q3?"
```

**Ingest output**
```
Ingesting 2 PDF(s)
  Parsing report.pdf
    Saved image → report_a1b2c3d4.png
    Captioned: Bar chart showing quarterly revenue from Q1–Q4 2023...
    142 nodes from report.pdf
Building FAISS index over 142 nodes
Index saved → data/storage
```

**Query output**
```
────────────────────────────────────────────────────────────
Q: What does the revenue chart show for Q3?
────────────────────────────────────────────────────────────
The bar chart on page 12 shows Q3 revenue at $4.2M, up 18% from Q2...

Sources: report.pdf p.12
Images referenced:
  data/extracted_images/report_a1b2c3d4.png
```

---

## Configuration

All settings live in `config.py`.

| Variable | Default | Description |
|---|---|---|
| `LLM_MODEL` | `gpt-4o` | Used for both VLM captioning and answer synthesis |
| `EMBED_MODEL` | `text-embedding-3-small` | Must match FAISS index dimension (1536) |
| `TOP_K` | `6` | Nodes retrieved per retriever before RRF fusion |
| `TEMPERATURE` | `0.2` | Low for factual document Q&A |

---

## Dependencies

- [LlamaIndex](https://github.com/run-llama/llama_index) — document parsing, chunking, indexing, retrieval
- [Unstructured](https://github.com/Unstructured-IO/unstructured) — `partition_pdf` with `hi_res` layout detection
- [FAISS](https://github.com/facebookresearch/faiss) — persistent vector store
- OpenAI `gpt-4o` — VLM captioning + answer synthesis
- OpenAI `text-embedding-3-small` — node embeddings


## References

**Retrieval & RAG**

- Lewis, P. et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.* NeurIPS. https://arxiv.org/abs/2005.11401
- Cormack, G. V., Clarke, C. L. A., & Buettcher, S. (2009). *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods.* SIGIR. https://dl.acm.org/doi/10.1145/1571941.1572114
- Robertson, S. & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond.* Foundations and Trends in Information Retrieval. https://www.staff.city.ac.uk/~sbrp622/papers/foundations_bm25_review.pdf

**Multimodal & Vision**

- OpenAI (2024). *GPT-4 Technical Report.* https://arxiv.org/abs/2303.08774
- Radford, A. et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision (CLIP).* ICML. https://arxiv.org/abs/2103.00020

**Chunking strategies**

- Kamradt, G. (2023). *Semantic Chunking.* https://github.com/FullStackRetrieval-com/RetrievalTutorials
- LlamaIndex. *Auto-Merging Retriever (Parent-Child).* https://docs.llamaindex.ai/en/stable/examples/retrievers/auto_merging_retriever

**Vector search**

- Johnson, J., Douze, M., & Jégou, H. (2019). *Billion-scale similarity search with GPUs (FAISS).* IEEE Transactions on Big Data. https://arxiv.org/abs/1702.08734

**PDF parsing**

- Unstructured.io. *Unstructured: Pre-processing library for LLM data pipelines.* https://github.com/Unstructured-IO/unstructured

**Security**

- OWASP. *LLM01: Prompt Injection.* OWASP Top 10 for LLM Applications. https://owasp.org/www-project-top-10-for-large-language-model-applications
- Perez, F. & Ribeiro, I. (2022). *Ignore Previous Prompt: Attack Techniques For Language Models.* https://arxiv.org/abs/2211.09527

**Data validation**

- Pydantic. *Pydantic v2 Documentation.* https://docs.pydantic.dev

---

## Built with assistance from

- [Claude](https://claude.ai) (Anthropic) — architecture design, code review, and documentation
