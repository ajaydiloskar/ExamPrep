import shutil
import subprocess
from pathlib import Path
import pymupdf as pdf


def ocr(image):
    # Tesseract reads image bytes through stdin, so no temporary files are needed.
    program = shutil.which("tesseract") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if not Path(program).is_file():
        raise ValueError("Scans need Tesseract OCR. Install it or paste the text instead.")
    result = subprocess.run([program, "stdin", "stdout", "-l", "eng"], input=image,
                            capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError("OCR failed. Check that English language data is installed.")
    return result.stdout.decode("utf8")


def extract(name, data):
    ext = Path(name).suffix.lower()
    if ext == ".txt":
        return data.decode("utf-8-sig").split("\f")
    if ext in (".png", ".jpg", ".jpeg"):
        return [ocr(data)]
    if ext != ".pdf":
        raise ValueError("Choose PDF, TXT, JPG or PNG.")
    pages = []
    with pdf.open(stream=data, filetype="pdf") as doc:
        if doc.needs_pass:
            raise ValueError("Please use an unlocked PDF.")
        for page in doc:
            body = page.get_text(sort=True)
            if not body.strip() and page.get_images():
                body = ocr(page.get_pixmap(dpi=180).tobytes("png"))
            pages.append(body)
    return pages
