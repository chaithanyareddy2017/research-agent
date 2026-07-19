from flask import Flask, render_template, request, Response, session, jsonify
import json

from fetcher import fetch_papers
from cleaner import prepare_context
from agent import draft_summary, critique_draft, revise_summary, extract_keywords, filter_relevant_papers

app = Flask(__name__)
app.secret_key = "arxiv-secret-key-2024"

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/api/summarize", methods=["POST"])
def summarize():
    topic = request.form["topic"]

    # Step 1 - Extract clean keywords from user question
    keywords = extract_keywords(topic)

    # Step 2 - Fetch papers using keywords
    papers = fetch_papers(keywords.strip(), max_results=5)

    # Step 3 - Filter irrelevant papers
    papers = filter_relevant_papers(topic, papers)

    # Step 4 - Prepare context
    context = prepare_context(papers)

    # Step 5 - Agentic loop
    draft = draft_summary(context)
    critique_raw = critique_draft(context, draft)
    final = revise_summary(draft, critique_raw)

    # Step 6 - Parse critique
    critique_items = []
    try:
        critique_json = json.loads(critique_raw)
        for key, values in critique_json.items():
            label = key.replace("_", " ").title()
            for v in values:
                if v != "NONE":
                    critique_items.append(f"[{label}] {v}")
    except Exception:
        critique_items = [critique_raw]

    # Step 7 - Save to session for download
    session["topic"] = topic
    session["keywords"] = keywords
    session["final_summary"] = final
    session["draft"] = draft
    session["critique_items"] = critique_items
    session["papers"] = papers

    return jsonify({
        "topic": topic,
        "keywords": keywords,
        "papers": papers,
        "draft": draft,
        "critique_items": critique_items,
        "final_summary": final
    })


@app.route("/download")
def download():
    topic = session.get("topic", "report")
    keywords = session.get("keywords", "")
    final_summary = session.get("final_summary", "")
    draft = session.get("draft", "")
    critique_items = session.get("critique_items", [])
    papers = session.get("papers", [])

    lines = []
    lines.append(f"# Final Report: {topic}\n")
    lines.append(f"_Keywords used for search: {keywords}_\n")
    lines.append("## Introduction\n")
    lines.append(f"{final_summary}\n")
    lines.append("## Background and Context\n")
    for i, paper in enumerate(papers, 1):
        lines.append(f"### [{i}] {paper['title']}\n")
        lines.append(f"{paper['abstract']}\n")
    lines.append("## Editor Review Notes\n")
    for item in critique_items:
        lines.append(f"- {item}\n")
    lines.append("## Initial Draft\n")
    lines.append(f"{draft}\n")
    lines.append("## Final Summary\n")
    lines.append(f"{final_summary}\n")

    content = "\n".join(lines)
    filename = topic.strip().replace(" ", "_") + "_report.md"

    return Response(
        content,
        mimetype="text/markdown",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


if __name__ == "__main__":
    app.run(debug=True)