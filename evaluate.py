import csv
import sys
import ollama
from rag import ask

# usage: python evaluate.py results_after.csv
output_file = sys.argv[1] if len(sys.argv) > 1 else "results_before.csv"

with open("questions.csv", encoding="utf-8-sig") as f:
    questions = list(csv.DictReader(f))

results = []
total_time = 0

for number, row in enumerate(questions, start=1):
    answer, sources, seconds = ask(row["question"])
    total_time += seconds

    memory = 0
    for model in ollama.ps().models:
        memory += model.size

    row["answer"] = answer
    row["pages"] = [page for page, text in sources]
    row["seconds"] = seconds
    row["model_memory_gb"] = round(memory / 1024**3, 2)
    row["correct"] = ""   # filled by hand after checking the PDF
    row["made_up"] = ""
    results.append(row)
    print(number, "done in", seconds, "s")

with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("Average time:", round(total_time / len(results), 1), "s")