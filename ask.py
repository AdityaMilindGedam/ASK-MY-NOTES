from google import genai
from search import search

client = genai.Client()

def answer(question):
    results = search(question)
    if results[0][0] < 0.25:
        return "Not found in your notes."
    context = "\n\n".join(f"[{c['file']}, Page {c['page']}] {c['text']}" for _, c in results)
    prompt = f"""Answer using only the notes below. Cite the page like (unit1.pdf, Page 3).
If the notes don't contain the answer, say "Not found in your notes."

Notes:
{context}

Question: {question}"""
    response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
    return response.text

if __name__ == "__main__":
    while True:
        question = input("\nAsk (or press Enter to quit): ")
        if not question:
            break
        print(answer(question))
