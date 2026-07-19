import requests
import xml.etree.ElementTree as ET
import sys
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq()

NS = "{http://www.w3.org/2005/Atom}"

# --- fetch ---
def fetch_raw(topic):
    response = requests.get(
        "https://export.arxiv.org/api/query",
        params={
            "search_query": f"all:{topic}",
            "max_results": 3,
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
    )
    response.raise_for_status()
    return response.text

# --- parse ---
def parse_papers(raw_xml):
    root = ET.fromstring(raw_xml)
    papers = []
    for entry in root.findall(f"{NS}entry"):
        title = entry.find(f"{NS}title").text.strip()
        abstract = entry.find(f"{NS}summary").text.strip()
        papers.append({"title": title, "abstract": abstract})
    return papers

# --- format papers into one block of text ---
def prepare_context(papers):
    blocks = []
    for i, p in enumerate(papers, 1):
        blocks.append(f"[Paper {i}]\nTitle: {p['title']}\nAbstract: {p['abstract']}")
    return "\n\n".join(blocks)

# --- single LLM call ---
def draft_summary(context):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert ML researcher who writes clear technical summaries."
            },
            {
                "role": "user",
                "content": (
                    f"Here are 3 research paper abstracts:\n\n{context}\n\n"
                    "Write a clear, technical 150-word summary covering the key findings across all papers."
                )
            }
        ]
    )
    return response.choices[0].message.content
def critique_draft(context, draft):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.1,
        messages=[
            {
                "role": "system",
                "content": "You are a strict research editor. Return only valid JSON, no extra text."
            },
            {
                "role": "user",
                "content": (
                    f"Source abstracts:\n\n{context}\n\n"
                    f"Draft summary:\n\n{draft}\n\n"
                    "Review the draft against the abstracts using this rubric.\n"
                    "Return ONLY this JSON structure, nothing else:\n"
                    "{\n"
                    '  "unsupported_claims": ["claims in draft not backed by any abstract"],\n'
                    '  "missing_findings": ["key findings in abstracts missing from draft"],\n'
                    '  "vague_language": ["specific terms replaced with vague words"],\n'
                    '  "omitted_specifics": ["numbers, model names, methods not mentioned"]\n'
                    "}\n"
                    "Write NONE as the only list item if nothing found for that category."
                )
            }
        ]
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return raw
def revise_summary(draft, critique):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert ML researcher who writes precise technical summaries."
            },
            {
                "role": "user",
                "content": (
                    f"Original draft:\n\n{draft}\n\n"
                    f"Critique findings:\n\n{critique}\n\n"
                    "Rewrite the summary fixing every issue listed in the critique. "
                    "Keep it under 200 words. Be specific — use exact model names, "
                    "methods, and numbers from the source where available."
                )
            }
        ]
    )
    return response.choices[0].message.content

# --- run ---
topic = sys.argv[1] if len(sys.argv) > 1 else "reinforcement learning"

print(f"\nFetching papers on: {topic}")
raw = fetch_raw(topic)
papers = parse_papers(raw)
context = prepare_context(papers)

# Step 1 - Draft
print("Step 1: Drafting summary...\n")
draft = draft_summary(context)
print("=" * 50)
print("DRAFT SUMMARY")
print("=" * 50)
print(draft)

# Step 2 - Critique
print("\nStep 2: Critiquing draft...\n")
critique = critique_draft(context, draft)
print("=" * 50)
print("CRITIQUE")
print("=" * 50)
print(critique)

# Step 3 - Revise
print("\nStep 3: Revising summary...\n")
final = revise_summary(draft, critique)
print("=" * 50)
print("FINAL SUMMARY")
print("=" * 50)
print(final)