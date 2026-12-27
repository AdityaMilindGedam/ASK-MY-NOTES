import os
from sentence_transformers import SentenceTransformer
from chunk import get_chunks

model = SentenceTransformer("all-MiniLM-L6-v2")
chunks, vectors = [], None

def load(paths):
    global chunks, vectors
    if isinstance(paths, str):
        paths = [paths]
    new = []
    for path in paths:
        for c in get_chunks(path):
            c["file"] = os.path.basename(path)
            new.append(c)
    if not new:
        raise ValueError("No text found in these PDFs.")
    vectors = model.encode([c["text"] for c in new], normalize_embeddings=True)
    chunks = new

def search(question, k=5):
    q = model.encode(question, normalize_embeddings=True)
    scores = vectors @ q
    best = scores.argsort()[::-1][:k]
    return [(float(scores[i]), chunks[i]) for i in best]
