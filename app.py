import json, os, random, sys
from werkzeug.utils import secure_filename
from ask import client
from flask import Flask, request, jsonify
from search import load, search
from ask import answer

app = Flask(__name__)
ready = False

PAGE = """<!doctype html><meta charset="utf-8">
<title>Ask My Notes</title>
<style>
body{font-family:system-ui;color:#f4f4ff;max-width:720px;margin:auto;padding:24px;
min-height:100vh;background:linear-gradient(135deg,#0f0c29,#302b63,#24243e) fixed}
h1{font-size:2.4rem;background:linear-gradient(90deg,#a78bfa,#22d3ee);
-webkit-background-clip:text;color:transparent}
.box{padding:14px 18px;border-radius:18px;margin:12px 0;white-space:pre-wrap;
background:#ffffff14;border:1px solid #ffffff22;backdrop-filter:blur(12px);animation:in .3s}
.me{background:linear-gradient(90deg,#7c3aed,#4f46e5);margin-left:60px}.bot{margin-right:40px}
input,button{padding:11px 14px;border-radius:12px;border:1px solid #ffffff22;margin:4px}
button{background:#ffffff18;color:white;cursor:pointer;transition:.2s}
button:hover{transform:translateY(-2px);box-shadow:0 6px 20px #7c3aed88}
#q{width:65%}.opt{display:block;width:100%;text-align:left}
@keyframes in{from{opacity:0;transform:translateY(8px)}}
</style>
<h1>📚 Ask My Notes</h1>
<input type="file" id="pdf" accept=".pdf" multiple> <span id="status">Choose a PDF</span>
<div id="chat"></div>
<div>
<button class="chip">Summarise the main topics</button>
<button class="chip">Explain the hardest idea simply</button>
<button class="chip">Give me 3 exam questions</button>
</div>
<button id="quiz">🎯 Quiz me</button><br><input id="q" placeholder="Ask your notes..."><button id="go">Ask</button>
<script>
const $ = id => document.getElementById(id);
function add(text, who) {
  const d = document.createElement("div");
  d.className = "box " + who;
  d.textContent = text;
  $("chat").appendChild(d);
  d.scrollIntoView();
  return d;
}
async function post(url, body) {
  const r = await fetch(url, {method: "POST", body});
  return r.json();
}
$("pdf").onchange = async () => {
  const f = new FormData();
  for (const x of $("pdf").files) f.append("pdf", x);
  $("status").textContent = "Reading your notes...";
  $("status").textContent = (await post("/upload", f)).message;
};
async function ask(q) {
  if (!q) return;
  add(q, "me");
  $("q").value = "";
  const box = add("🤔 Thinking...", "bot");
  const f = new FormData();
  f.append("question", q);
  const data = await post("/ask", f);
  box.textContent = data.answer;
  for (const s of data.sources) {
    const d = document.createElement("details");
    const t = document.createElement("summary");
    t.textContent = s.file + ", page " + s.page;
    d.append(t, s.text);
    box.appendChild(d);
  }
}
$("go").onclick = () => ask($("q").value.trim());
$("q").onkeydown = e => { if (e.key === "Enter") $("go").click(); };
document.querySelectorAll(".chip").forEach(b => b.onclick = () => ask(b.textContent));
let right = 0, total = 0;
$("quiz").onclick = async () => {
  const box = add("🎲 Making a question...", "bot");
  const data = await (await fetch("/quiz")).json();
  box.textContent = data.error || data.question;
  if (data.error) return;
  let done = false;
  data.options.forEach((text, i) => {
    const b = document.createElement("button");
    b.className = "opt";
    b.textContent = text;
    b.onclick = () => {
      if (done) return;
      done = true;
      total++;
      if (i === data.correct) right++;
      const msg = i === data.correct ? "🎉 Correct!" : "❌ Answer: " + data.options[data.correct];
      add(msg + " | Score " + right + "/" + total + " | Page " + data.page, "bot");
    };
    box.appendChild(b);
  });
};
</script>"""

@app.route("/")
def home():
    return PAGE

@app.route("/upload", methods=["POST"])
def upload():
    global ready
    try:
        os.makedirs("uploads", exist_ok=True)
        paths = []
        for f in request.files.getlist("pdf"):
            path = os.path.join("uploads", secure_filename(f.filename))
            f.save(path)
            paths.append(path)
        load(paths)
        ready = True
        return jsonify(message="Notes ready ✅")
    except Exception as e:
        ready = False
        return jsonify(message=f"Error: {e}")

@app.route("/ask", methods=["POST"])
def ask_route():
    if not ready:
        return jsonify(answer="Upload a PDF first.", sources=[])
    try:
        q = request.form["question"]
        reply = answer(q)
        sources = [] if "Not found" in reply else [c for _, c in search(q, 3)]
        return jsonify(answer=reply, sources=sources)
    except Exception as e:
        return jsonify(answer=f"Error: {e}", sources=[])

@app.route("/quiz")
def quiz():
    if not ready:
        return jsonify(error="Upload a PDF first.")
    try:
        chunks = sys.modules["search"].chunks
        c = random.choice([c for c in chunks if len(c["text"]) > 200] or chunks)
        prompt = ("Write one multiple-choice question using only this text. "
                  "Return JSON with keys question, options (4 strings), correct (index 0-3). "
                  "Text: " + c["text"])
        r = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt,
                                           config={"response_mime_type": "application/json"})
        return jsonify(**json.loads(r.text), page=f'{c["page"]} of {c["file"]}')
    except Exception as e:
        return jsonify(error=f"Error: {e}")

if __name__ == "__main__":
    app.run(port=8000)
