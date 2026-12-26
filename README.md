# Ask My College Assistant

A chatbot that answers questions from college PDFs, such as the syllabus and exam rules, and lists the files and pages it searched. It runs on your own computer, with no paid API key.

## How it works

1. `ingest.py` reads the PDFs, splits the text into chunks and stores their embeddings in ChromaDB.
2. `rag.py` finds the 4 chunks closest to a question and asks a local model to answer from them.
3. `app.py` provides the web page.
4. Admins can log in from the sidebar to upload and index new PDFs.
5. `eval.py` runs a set of test questions to check accuracy.
6. Answer ratings and optional comments are saved to `feedback.csv`.

## Tech stack

Python 3.12, Streamlit, Ollama (`llama3.2`, `nomic-embed-text`), ChromaDB,
pypdf, PyMuPDF, pytesseract, and Tesseract OCR

## Setup (Windows)

Install Python 3.12, Git, [Ollama](https://ollama.com), and Tesseract OCR at
`C:\Program Files\Tesseract-OCR\tesseract.exe` with the `eng` and `tam`
language data. Also install the [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe). Then run:

```bash
git clone https://github.com/nehaps1825/ask-my-college.git
cd ask-my-college
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
ollama pull llama3.2
ollama pull nomic-embed-text
mkdir data
```

Copy your PDFs into `data`, then run:

```bash
python ingest.py
Open http://localhost:8501 in your browser.
streamlit run app.py
```

To enable PDF uploads, create `.streamlit/secrets.toml` and set an admin
password:

```toml
admin_password = "choose-a-strong-password"
```

The file is ignored by Git. In the app's sidebar, log in under **Admin** to
upload a PDF into `data/` and index it.
Feedback is stored locally in `feedback.csv`, which is also ignored by Git.

<!-- Open http://localhost:8501 in your browser. -->

## Limitations

- Pages with fewer than 50 extractable characters are OCRed with English and
  Tamil language data; OCR accuracy depends on scan quality.
- Answers can be wrong, so check important details in the original document.
- If you remove or replace a PDF, delete the `db` folder and run `ingest.py` again.

## Planned improvements

- Tamil language support
- Accuracy testing with a set of sample questions