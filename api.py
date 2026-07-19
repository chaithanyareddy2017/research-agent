from flask import Flask, render_template, request, Response, session, jsonify
import json
import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib import colors

from fetcher import fetch_papers
from cleaner import prepare_context
from agent import draft_summary, critique_draft, revise_summary, extract_keywords, filter_relevant_papers

app = Flask(__name__)
app.secret_key = "arxiv-secret-key-2024"

# In-memory store — replaces session for large data
last_result = {}

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/api/summarize", methods=["POST"])
def summarize():
    global last_result

    topic = request.form["topic"]

    keywords = extract_keywords(topic)
    papers = fetch_papers(keywords.strip(), max_results=5)
    papers = filter_relevant_papers(topic, papers)
    context = prepare_context(papers)

    draft = draft_summary(context)
    critique_raw = critique_draft(context, draft)
    final = revise_summary(draft, critique_raw)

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

    # Store in memory — no size limit
    last_result = {
        "topic": topic,
        "keywords": keywords,
        "final_summary": final,
        "draft": draft,
        "critique_items": critique_items,
        "papers": papers
    }

    return jsonify(last_result)


@app.route("/download")
def download():
    global last_result

    if not last_result:
        return "No report generated yet. Please submit a topic first.", 400

    topic = last_result.get("topic", "report")
    keywords = last_result.get("keywords", "")
    final_summary = last_result.get("final_summary", "")
    draft = last_result.get("draft", "")
    critique_items = last_result.get("critique_items", [])
    papers = last_result.get("papers", [])

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=18,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a1a1a"),
        spaceAfter=12,
        leading=22
    )
    h2_style = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=13,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#1a1a1a"),
        spaceBefore=16,
        spaceAfter=6,
        leading=16
    )
    h3_style = ParagraphStyle(
        "H3",
        parent=styles["Heading3"],
        fontSize=11,
        fontName="Helvetica-Bold",
        textColor=colors.HexColor("#2d2d2d"),
        spaceBefore=10,
        spaceAfter=4,
        leading=14
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        fontName="Helvetica",
        textColor=colors.HexColor("#333333"),
        leading=15,
        spaceAfter=8
    )
    italic_style = ParagraphStyle(
        "Italic",
        parent=styles["Normal"],
        fontSize=10,
        fontName="Helvetica-Oblique",
        textColor=colors.HexColor("#555555"),
        leading=15,
        spaceAfter=8
    )
    meta_style = ParagraphStyle(
        "Meta",
        parent=styles["Normal"],
        fontSize=9,
        fontName="Helvetica",
        textColor=colors.HexColor("#888888"),
        spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        "Bullet",
        parent=styles["Normal"],
        fontSize=10,
        fontName="Helvetica",
        textColor=colors.HexColor("#444444"),
        leftIndent=16,
        leading=14,
        spaceAfter=4
    )

    story = []

    story.append(Paragraph(f"Final Report: {topic}", title_style))
    story.append(Paragraph(f"Keywords searched: {keywords}", meta_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dddddd")))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Introduction", h2_style))
    story.append(Paragraph(final_summary.replace('\n', '<br/>'), body_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Background and Context", h2_style))
    story.append(Paragraph(
        f"The following papers were retrieved from arXiv and analyzed for: <i>{topic}</i>.",
        body_style
    ))
    story.append(Spacer(1, 6))

    for i, paper in enumerate(papers, 1):
        story.append(Paragraph(f"[{i}] {paper['title']}", h3_style))
        story.append(Paragraph(paper['abstract'].replace('\n', ' '), body_style))
        story.append(Spacer(1, 4))

    story.append(Paragraph("Editor Review Notes", h2_style))
    if critique_items:
        for item in critique_items:
            story.append(Paragraph(f"› {item}", bullet_style))
    else:
        story.append(Paragraph("No major issues found.", body_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Initial Draft", h2_style))
    story.append(Paragraph(draft.replace('\n', '<br/>'), italic_style))
    story.append(Spacer(1, 8))

    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dddddd")))
    story.append(Spacer(1, 8))

    story.append(Paragraph("Final Summary", h2_style))
    story.append(Paragraph(final_summary.replace('\n', '<br/>'), body_style))

    doc.build(story)
    buffer.seek(0)

    filename = topic.strip().replace(" ", "_") + "_report.pdf"

    return Response(
        buffer.getvalue(),
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


if __name__ == "__main__":
    app.run(debug=True)