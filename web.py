import os
import sys
from pathlib import Path
from flask import Flask, render_template_string, request

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from research_team.app import run_demo

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Grounded AI Research Team</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 780px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; color: #111; }
    form { display: flex; gap: 0.5rem; margin-bottom: 1.5rem; }
    input[type=text] { flex: 1; padding: 0.6rem 0.75rem; border: 1px solid #ccc; border-radius: 6px; font-size: 1rem; }
    button { padding: 0.6rem 1rem; background: #111; color: #fff; border: 0; border-radius: 6px; cursor: pointer; }
    .card { border: 1px solid #e2e2e2; border-radius: 8px; padding: 1rem; margin-bottom: 1rem; background: #fafafa; }
    .badge { display: inline-block; padding: 0.15rem 0.5rem; border-radius: 4px; font-size: 0.85rem; background: #dcfce7; color: #166534; }
    pre { white-space: pre-wrap; word-break: break-word; font-size: 0.9rem; }
  </style>
</head>
<body>
  <h1>Grounded AI Research Team</h1>
  <p>Multi-agent pipeline with task planning, scoped handoffs, cached tools, canonical URL memory, citation verification, and budget guards.</p>
  <form method="get">
    <input type="text" name="topic" value="{{ topic }}" placeholder="Enter a research topic..." />
    <button type="submit">Run Pipeline</button>
  </form>

  <div class="card">
    <h3>Citation &amp; Overlap Check <span class="badge">ok: {{ result.check.ok }}</span></h3>
    {% for s in result.check.sentences %}
      <p><strong>[{{ s.status }} · overlap {{ s.support }}]</strong> {{ s.text }}</p>
    {% endfor %}
  </div>

  <div class="card">
    <h3>Canonical Sources ({{ result.sources|length }})</h3>
    <ul>
      {% for src in result.sources %}
        <li><strong>{{ src.id }}</strong> — {{ src.title }} (<code>{{ src.url }}</code>)</li>
      {% endfor %}
    </ul>
  </div>

  <div class="card">
    <h3>Budget Summary</h3>
    <pre>{{ budget_json }}</pre>
  </div>
</body>
</html>
"""

@app.route("/")
def index():
    import json
    topic = request.args.get("topic", "shared memory and budget guards").strip() or "shared memory and budget guards"
    result = run_demo(topic)
    return render_template_string(
        HTML,
        topic=topic,
        result=result,
        budget_json=json.dumps(result["budget_summary"], indent=2),
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=True)