import time
import pymupdf
import chromadb
import ollama
from rank_bm25 import BM25Okapi

db = chromadb.PersistentClient("db")
collection = db.get_or_create_collection("doc")


def build_index():
    pdf = pymupdf.open("doc.pdf")
    for page_no, page in enumerate(pdf, start=1):
        text = page.get_text()
        # 800 characters per chunk, 100 overlap so sentences aren't lost at the edges
        for start in range(0, len(text), 700):
            collection.upsert(
                ids=[f"{page_no}-{start}"],
                documents=[text[start:start + 800]],
                metadatas=[{"page": page_no}],
            )


# only needed the first time
if collection.count() == 0:
    build_index()

# keyword index over the same chunks
chunks = collection.get()
bm25 = BM25Okapi([text.lower().split() for text in chunks["documents"]])


def search(question):
    by_meaning = collection.query(query_texts=[question], n_results=10)["ids"][0]

    scores = bm25.get_scores(question.lower().split())
    best = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:10]
    by_keyword = [chunks["ids"][i] for i in best]

    # a chunk ranked high in either list gets more points
    points = {}
    for ranking in (by_meaning, by_keyword):
        for rank, chunk_id in enumerate(ranking):
            points[chunk_id] = points.get(chunk_id, 0) + 1 / (60 + rank)
    top = sorted(points, key=points.get, reverse=True)[:4]

    picked = []
    for chunk_id in top:
        i = chunks["ids"].index(chunk_id)
        picked.append((chunks["metadatas"][i]["page"], chunks["documents"][i]))
    return picked


def ask(question):
    start_time = time.time()

    sources = search(question)
    context = ""
    for page, text in sources:
        context += f"[Page {page}] {text}\n\n"

    prompt = f"""Answer only from the context, briefly, and cite the page like (Page 3).
If the answer is missing, reply exactly: Not in the document
Context:
{context}
Question: {question}"""

    response = ollama.chat(
        model="phi4-mini",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0},
    )
    seconds = round(time.time() - start_time, 1)
    return response["message"]["content"], sources, seconds


if __name__ == "__main__":
    answer, sources, seconds = ask(input("Question: "))
    print(answer)
    print("Time:", seconds, "seconds")