# ScholarLens

A local Pattern Recognition project for comparing previous-year questions and locating study material. All sample questions and notes are illustrative. No API key, account or separate database setup is needed.

## Start in VS Code on Windows

1. Install 64-bit Python 3.12, VS Code and the Microsoft Python extension. Extract the ZIP first.
2. Open the inner ScholarLens folder containing app.py using File → Open Folder. Choose Terminal → New Terminal.
3. Run these commands one at a time. Installation needs an internet connection.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Open http://127.0.0.1:5000 in a browser. Keep the terminal running. Press Ctrl+C to stop. Next time only run the last command. For the VS Code Run button, use Ctrl+Shift+P → Python: Select Interpreter and select the .venv interpreter before running app.py.

If py is missing, try python --version and use python instead of py -3.12 if it shows 3.12. If port 5000 is busy, change port=5000 at the bottom of app.py to port=5050 and open http://127.0.0.1:5050.

## macOS or Linux with Python 3.12

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

## First demonstration

Click **Try the sample papers** on an empty workspace. At 55% expect 10 questions, 3 cross-paper pairs and 60 marks. Search KNN, expand the first notes result and check page 2. Click the amber match to jump to its partner. Set the threshold to 99 and the Parzen pair drops out. Export CSV includes all questions at the selected threshold. Search and the checkbox only change the screen. Remove sample files before starting your own analysis.

## Use your documents

- Choose Paper for each exam. Use a separate title for each year. A single file represents one exam. Use numbered questions like the samples and end each with [5] or (5 marks). Unnumbered text should have one complete question per line. Avoid mixing styles. Split question numbers and subparts can be misread. The parser works page by page. Check and correct difficult layouts by pasting cleaned text.
- Choose Syllabus. Enter one topic per line, e.g. “Graph theory: BFS DFS traversal”. Repeat a label with different examples to supply more neighbors.
- Choose Notes for a textbook or notes. Results display the physical PDF page number and extracted text. TXT files are a single page unless separated by form feeds.
- Give pasted text a title. Upload one file at a time. The request limit is 50 MB including form data. Use smaller chapters for large books.
- Optional OCR for PNG/JPG or PDF pages containing images without a text layer requires the separate Tesseract executable with English data. Add its folder to PATH and restart VS Code. Check with tesseract --version. The standard Windows location C:\Program Files\Tesseract-OCR is also detected. OCR can be slow and may miss handwriting, equations or scans with partial text layers.
- Extracted text remains in study.db beside app.py. Remove documents with ×. Keep the database private and exclude it when sharing code. Run locally with trusted files.

## Read the code

1. documents.py reads PDF text with PyMuPDF and runs optional OCR.
2. recognition.py removes common words and expands abbreviations. For each term it computes (1 + ln(count)) × (1 + ln((1 + document count)/(1 + documents containing term))). Each question, syllabus line and notes page is a document. Vectors are divided by their length. Their dot product gives cosine similarity.
3. For each question, up to three closest syllabus examples vote for a label using their similarities as weights. No overlap gives Unassigned. The three highest scoring notes pages with positive overlap are shown. Cross-paper comparisons use the chosen threshold. With Q questions, P pages and T syllabus lines, the number of comparisons grows as O(Q² + QP + QT). Each comparison also scans the question's distinct terms.
4. app.py handles forms, SQLite and CSV. web/index.html and web/static/style.css handle the interface.

Scores measure vocabulary overlap. Even 100% can hide different meanings after preprocessing. Review matches manually. Adding documents can change IDF weights. Marks are summed across all parsed questions including optional alternatives. Topic counts describe the imported papers only.

Run automated tests with the same interpreter used for app.py, replacing app.py with -m unittest -v. Tests use temporary databases.
