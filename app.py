import csv
import io
import sqlite3
from pathlib import Path
from contextlib import closing
from flask import Flask, request, redirect, render_template, Response, abort
from documents import extract
from recognition import analyse

ROOT = Path(__file__).resolve().parent
app = Flask(__name__, template_folder="web", static_folder="web/static")
app.config.update(DATABASE=ROOT / "study.db", MAX_CONTENT_LENGTH=50*1024*1024,
                  TRUSTED_HOSTS=["localhost", "127.0.0.1"])
KINDS = ["Paper", "Notes", "Syllabus"]


def save(db, kind, name, pages):
    if not any(p.strip() for p in pages):
        raise ValueError("No text found. Try a clearer scan or paste the text.")
    if db.execute("SELECT 1 FROM pages WHERE name=?", (name,)).fetchone():
        raise ValueError("That name is already in use. Choose a different title.")
    for number, body in enumerate(pages, 1):
        db.execute("INSERT INTO pages(kind,name,page,body) VALUES (?,?,?,?)", (kind, name, number, body))


@app.route("/", methods=["GET", "POST"])
@app.get("/report.csv")
def home():
    limit = max(1, min(100, request.values.get("limit", 55, type=int)))
    with closing(sqlite3.connect(app.config["DATABASE"])) as db:
        db.execute("CREATE TABLE IF NOT EXISTS pages(kind TEXT,name TEXT,page INTEGER,body TEXT,demo INTEGER DEFAULT 0,PRIMARY KEY(name,page))")
        if request.method == "POST":
            if request.headers.get("Sec-Fetch-Site") == "cross-site":
                abort(403)
            action = request.form["action"]
            name = request.form.get("name", "").strip()
            try:
                # Save all pages together. A failed import leaves the database unchanged.
                with db:
                    if action == "remove":
                        db.execute("DELETE FROM pages WHERE name=?", (name,))
                    elif action == "clear_demo":
                        db.execute("DELETE FROM pages WHERE demo=1")
                    elif action == "demo":
                        for file in sorted((ROOT / "samples").iterdir()):
                            if file.suffix in (".txt", ".pdf"):
                                kind = file.stem.split("_")[0]
                                save(db, kind, file.name, extract(file.name, file.read_bytes()))
                                db.execute("UPDATE pages SET demo=1 WHERE name=?", (file.name,))
                    elif action == "add":
                        kind = request.form["kind"]
                        if kind not in KINDS:
                            abort(400)
                        upload = request.files.get("file")
                        body = request.form["body"].strip()
                        if upload and body:
                            raise ValueError("Use either a file or pasted text per import.")
                        if upload:
                            name = name or Path(upload.filename).name
                            pages = extract(upload.filename, upload.read())
                        else:
                            if not name:
                                raise ValueError("Give the pasted text a title.")
                            pages = [body]
                        save(db, kind, name, pages)
                    else:
                        abort(400)
                return redirect(f"/?limit={limit}")
            except ValueError as error:
                message = str(error)
            except Exception:
                app.logger.exception("Import failed")
                message = "Could not import this document. Check the file format or paste the text."
        else:
            message = ""
        pages = db.execute("SELECT kind,name,page,body FROM pages ORDER BY rowid").fetchall()
        demo = db.execute("SELECT 1 FROM pages WHERE demo=1").fetchone()
        files = db.execute("SELECT kind,name,count(*) FROM pages GROUP BY kind,name").fetchall()

    rows, counts = analyse(pages, limit)
    if request.path == "/report.csv":
        return report(rows)
    return render_template("index.html", demo=demo, rows=rows, counts=counts, files=files, kinds=KINDS,
                           limit=limit, message=message, pairs=sum(len(r["matches"]) for r in rows)//2,
                           marks=sum(r["marks"] or 0 for r in rows))


def report(rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Paper", "Page", "Question", "Topic", "Marks", "Similar IDs (%)", "Notes"])
    for i, row in enumerate(rows, 1):
        matches = ", ".join(f"Q{j+1} ({s}%)" for s, j in row["matches"])
        notes = ", ".join(f"{n} p.{p} ({s}%)" for s, n, p, _ in row["notes"])
        cells = [i, row["source"], row["page"], row["text"], row["topic"], row["marks"], matches, notes]
        # Keep imported text from being interpreted as a spreadsheet formula.
        writer.writerow(["'" + x if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@")) else x for x in cells])
    return Response("\ufeff"+output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":"attachment; filename=revision.csv"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
