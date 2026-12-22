"""Small, readable implementations of the text matching algorithms."""
import math
import re
from collections import Counter

STOP = set("a an the and or of to in for by is on what how does do with as are its explain define describe discuss write short note notes give example using use illustrate derive state about briefly detail".split())
ALIASES = {"bayesian":"bayes", "neighbours":"neighbor", "neighbour":"neighbor",
           "neighbors":"neighbor", "windows":"window", "classes":"class",
           "features":"feature", "probabilities":"probability", "classifiers":"classifier",
           "classification":"classifier", "estimation":"estimate", "clustering":"cluster"}


def words(text):
    text = text.lower().replace("-", " ")
    # Expand abbreviations before counting words so both forms can match.
    for key, value in {"knn":"k nearest neighbor", "dft":"discrete fourier transform",
                       "pca":"principal component analysis", "mle":"maximum likelihood estimate"}.items():
        text = re.sub(r"\b" + key + r"\b", value, text)
    return [ALIASES.get(w, w) for w in re.findall(r"[^\W\d_]+", text) if w not in STOP]


def vectors(documents):
    counts = [Counter(words(doc)) for doc in documents]
    frequency = Counter()
    for row in counts:
        frequency.update(row.keys())  # Count each word only once per document.

    result = []
    for row in counts:
        vector = {}
        for word, count in row.items():
            # Rare terms carry more information than common terms.
            idf = 1 + math.log((1 + len(counts)) / (1 + frequency[word]))
            vector[word] = (1 + math.log(count)) * idf
        length = math.sqrt(sum(x*x for x in vector.values()))
        result.append({w: x/length for w, x in vector.items()})
    return result


def cosine(a, b):
    # The vectors already have unit length, so cosine is just the dot product.
    return min(1.0, sum(x * b.get(w, 0) for w, x in a.items()))


NUMBER = re.compile(r"^\s*(?:(?:q(?:uestion)?\.?\s*)?\d{1,3}\s*[.):\-]|\(\d+\)|q\.?\s*\d+\b|\([a-h]\))\s*", re.I)
MARKS = re.compile(r"\s*[\[(](\d{1,2})\s*(?:marks?)?[\])]\s*$", re.I)


def questions(page):
    lines = [s.strip() for s in page.splitlines() if s.strip()]
    # Join wrapped lines in numbered exam papers. For plain input use one line per question.
    if any(NUMBER.match(s) for s in lines):
        joined = []
        for line in lines:
            if NUMBER.match(line):
                joined.append(NUMBER.sub("", line))
            elif joined:
                joined[-1] += " " + line
        lines = joined
    for line in lines:
        match = MARKS.search(line)
        question = MARKS.sub("", line).strip()
        if question:
            yield question, int(match[1]) if match else None


def analyse(pages, threshold):
    rows, notes, topics = [], [], []
    for kind, name, page, body in pages:
        if kind == "Paper":
            for q, marks in questions(body):
                rows.append(dict(source=name, page=page, text=q, marks=marks, matches=[]))
        elif kind == "Notes":
            notes.append((name, page, body))
        else:
            for line in body.splitlines():
                if line.strip():
                    topics.append((line.split(":")[0].strip(), line))

    docs = [r["text"] for r in rows] + [t[1] for t in topics] + [n[2] for n in notes]
    features = vectors(docs)
    start = len(rows)
    totals = Counter()
    for i, row in enumerate(rows):
        v = features[i]
        # Weighted k-NN. More than one syllabus example can have the same label.
        scores = [(cosine(v, features[start+j]), label) for j, (label, _) in enumerate(topics)]
        votes = Counter()
        for score, label in sorted(scores, reverse=True)[:3]:
            if score > 0:
                votes[label] += score
        row["topic"] = votes.most_common(1)[0][0] if votes else "Unassigned"
        totals[row["topic"]] += 1

        ranked = []
        for j, (name, page, body) in enumerate(notes):
            score = cosine(v, features[start+len(topics)+j])
            if score > 0:
                ranked.append((round(score*100, 1), name, page, body))
        row["notes"] = sorted(ranked, reverse=True)[:3]

        # Only compare with earlier papers so each pair is counted once.
        for j in range(i):
            if rows[j]["source"] == row["source"]:
                continue
            score = cosine(v, features[j])
            if score + 1e-10 >= threshold/100:
                pct = round(score*100, 1)
                row["matches"].append((pct, j))
                rows[j]["matches"].append((pct, i))
    for row in rows:
        row["matches"].sort(reverse=True)
    return rows, totals.most_common()
