# Ask My Notes

A web app that answers questions from a lecture PDF and cites page numbers.

## How it works
1. Extracts text from the PDF with pypdf
2. Splits it into chunks of up to 150 words (30-word overlap)
3. Embeds them with all-MiniLM-L6-v2 (Sentence-Transformers)
4. Retrieves the 5 chunks closest to the question
5. Gemini answers using only those chunks, or says "Not found in your notes."

## Run it
```
git clone https://github.com/AdityaMilindGedam/ask-my-notes.git
cd ask-my-notes
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-key"
python app.py
```
Open http://127.0.0.1:8000

## Evaluation
30 hand-written questions on one 24-page Arduino PDF, graded manually.
28 of 29 scored questions passed; 1 was not scored due to a network error.
Retrieval was raised from 3 to 5 chunks after a miss on this same set,
so this is not a measure of general accuracy.

## Limitations
- Cannot read text inside images or scanned pages
- Tested on one PDF only
- Runs locally, one document at a time
