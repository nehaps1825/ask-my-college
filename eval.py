import csv
import time
from pathlib import Path

from rag import ask


BASE_DIR = Path(__file__).resolve().parent
QUESTIONS_FILE = BASE_DIR / "questions.csv"
RESULTS_FILE = BASE_DIR / "results.csv"


def main():
    if not QUESTIONS_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {QUESTIONS_FILE}")

    with QUESTIONS_FILE.open("r", encoding="utf-8-sig", newline="") as input_file:
        reader = csv.DictReader(input_file)

        if not reader.fieldnames:
            raise ValueError("questions.csv has no header row")

        field_names = {name.strip().lower(): name for name in reader.fieldnames}
        if "question" not in field_names or "expected" not in field_names:
            raise ValueError("questions.csv must contain 'question' and 'expected' columns")

        question_column = field_names["question"]
        expected_column = field_names["expected"]
        output_fields = ["question", "expected", "answer", "sources", "time_taken", "correct"]

        with RESULTS_FILE.open("w", encoding="utf-8", newline="") as output_file:
            writer = csv.DictWriter(output_file, fieldnames=output_fields)
            writer.writeheader()

            for row in reader:
                question = row[question_column]
                expected = row[expected_column]

                started_at = time.perf_counter()
                answer, sources = ask(question)
                elapsed = time.perf_counter() - started_at

                writer.writerow(
                    {
                        "question": question,
                        "expected": expected,
                        "answer": answer,
                        "sources": "; ".join(sources),
                        "time_taken": f"{elapsed:.3f}",
                        "correct": "",
                    }
                )


if __name__ == "__main__":
    main()
