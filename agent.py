from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq()

def draft_summary(context: str) -> str:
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
                    f"Here are research paper abstracts:\n\n{context}\n\n"
                    "Write a clear, technical 150-word summary covering "
                    "the key findings across all papers."
                )
            }
        ]
    )
    return response.choices[0].message.content

def critique_draft(context: str, draft: str) -> str:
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

def revise_summary(draft: str, critique: str) -> str:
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

def extract_keywords(topic: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": (
                    "Extract 2-4 concise academic search keywords from the user's question. "
                    "Return only the keywords separated by spaces, nothing else. No explanation."
                )
            },
            {
                "role": "user",
                "content": f"Question: {topic}"
            }
        ]
    )
    return response.choices[0].message.content.strip()


def filter_relevant_papers(topic: str, papers: list) -> list:
    filtered = []
    for paper in papers:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            temperature=0,
            messages=[
                {
                    "role": "system",
                    "content": "Answer only YES or NO. Nothing else."
                },
                {
                    "role": "user",
                    "content": (
                        f"User question: {topic}\n\n"
                        f"Paper title: {paper['title']}\n"
                        f"Abstract: {paper['abstract'][:300]}\n\n"
                        "Is this paper directly relevant to the user's question?"
                    )
                }
            ]
        )
        answer = response.choices[0].message.content.strip().upper()
        if "YES" in answer:
            filtered.append(paper)

    # Fallback — if nothing passes the filter return all papers
    return filtered if filtered else papers