from pypdf import PdfReader

reader = PdfReader("notes.pdf")

for number, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    print(f"--- Page {number} ---")
    print(text[:300])
