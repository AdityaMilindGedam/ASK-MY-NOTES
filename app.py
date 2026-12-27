from flask import Flask, request, render_template_string
from search import load
from ask import answer

app = Flask(__name__)
ready = False

PAGE = """<h1>Ask My Notes</h1>
<form method="post" enctype="multipart/form-data">
  <p>PDF: <input type="file" name="pdf" accept=".pdf"></p>
  <p><input name="question" placeholder="Ask a question" size="50" required></p>
  <button>Ask</button>
</form>
<p style="white-space: pre-wrap">{{ result }}</p>"""

@app.route("/", methods=["GET", "POST"])
def home():
    global ready
    result = ""
    if request.method == "POST":
        try:
            file = request.files.get("pdf")
            if file and file.filename:
                file.save("uploaded.pdf")
                load("uploaded.pdf")
                ready = True
            result = answer(request.form["question"]) if ready else "Upload a PDF first."
        except Exception as e:
            result = f"Error: {e}"
    return render_template_string(PAGE, result=result)

if __name__ == "__main__":
    app.run(port=8000)
