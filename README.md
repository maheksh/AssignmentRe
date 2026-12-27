# Campus Curriculum Assistant

I built this to ask questions about the AICTE AI & DS model curriculum without scrolling through the whole PDF. It runs on my laptop, shows the page it used, and is told to say "Not in the document" if it can't find the answer.

**Where it stands:** 19/25 correct, 0 made-up answers, 9.1 s average response time.

## How it works

The PDF is cut into small chunks. For each question I search them two ways, by meaning and by keywords, and give the best four to the model.

```mermaid
flowchart LR
    A[PDF] --> B[800-character chunks]
    B --> C[Vector search<br>all-MiniLM-L6-v2]
    B --> D[Keyword search<br>BM25]
    Q[Question] --> C
    Q --> D
    C --> E[Top 4 passages]
    D --> E
    E --> F[phi4-mini via Ollama]
    F --> G[Answer + passages]
```

| Part | Choice |
|---|---|
| Language model | phi4-mini (3.8B parameters) |
| Retrieval | ChromaDB + BM25, combined by rank |
| PDF reading | PyMuPDF |
| Screen | Streamlit |

## Running it (Windows)

1. Install Python 3.12 and [Ollama](https://ollama.com/download).
2. Open a terminal in this folder and run:

```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
ollama pull phi4-mini
.venv\Scripts\python -m streamlit run app.py
```

The curriculum PDF must be in this folder as `doc.pdf`. The first question triggers a one-time download of the embedding model (about 80 MB), in addition to the language model download. After that it works offline.

## Questions to try

- What is the total number of credits?
- What is the combined credit total of Basic Science and Engineering Science courses?
- What is the annual tuition fee? (not in the document)

## Running my test again

```
.venv\Scripts\python evaluate.py results_after.csv
```

For the "before" run, use the code in `rag_before.py` as `rag.py` (keep a copy of the hybrid version), then run `evaluate.py results_before.csv`. Scoring in the `correct` and `made_up` columns is done by hand.

## Troubleshooting

| Problem | Fix |
|---|---|
| `enable_truncation` error | `pip install "tokenizers<1"` (already in `requirements.txt`) |
| `py -3.12` not found | Install Python 3.12 and reopen the terminal |
| Cannot connect to Ollama | Start the Ollama app |
| Changed the PDF or chunking | Delete the `db` folder |

## Evaluation

25 questions: 10 easy, 10 hard, 5 not in the document.

| Measure | Before (vector) | After (BM25 + vector) |
|---|---|---|
| Accuracy | 19/25 (76%) | 19/25 (76%) |
| Easy / hard / missing | 8 / 6 / 5 | 8 / 6 / 5 |
| Made-up answers | 1 (4%) | 0 (0%) |
| Average response time | 9.1 s | 9.1 s |
| Model memory (language model only) | 2.94 GB | 2.94 GB |

I changed one thing: how passages are retrieved. I hoped accuracy would go up, but it stayed at 19/25. Questions 6 and 17 got fixed while 8 and 19 broke. The made-up answer did go away.

## Where it fails, and what I'd try next

1. Physics-I code and L-T-P (questions 8, 19): the table was not retrieved. Keep each table as one chunk.
2. Semester IV audit course (16): the table was not retrieved. Add the section heading to each table chunk.
3. Total Mathematics credits (13): not found and needs addition. Retrieve more chunks for total questions.

## What these numbers don't tell you

Most of my answerable questions come from a few pages, so I don't know how well it does on the rest of the document.

## Files

`app.py` screen, `rag.py` hybrid version, `rag_before.py` vector version, `evaluate.py` test run, `questions.csv`, `results_before.csv`, `results_after.csv`, `university_scores.xlsx`.
## Dashboard
<img width="1865" height="1020" alt="Screenshot 2026-12-27 172805" src="https://github.com/user-attachments/assets/e917edce-3be4-4447-a8fc-c481c9e9f0c8" />


