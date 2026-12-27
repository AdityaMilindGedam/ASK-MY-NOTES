from pypdf import PdfReader

def get_chunks(path, size=150, overlap=30):
    chunks = []
    reader = PdfReader(path)
    for number, page in enumerate(reader.pages, start=1):
        words = (page.extract_text() or "").split()
        for start in range(0, len(words), size - overlap):
            text = " ".join(words[start:start + size])
            chunks.append({"page": number, "text": text})
            if start + size >= len(words):
                break
    return chunks

if __name__ == "__main__":
    chunks = get_chunks("notes.pdf")
    print(len(chunks), "chunks")
    print(chunks[0])
