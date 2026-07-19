import re
import html

def clean_text(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r'\$.*?\$', '', text)
    text = re.sub(r'\\[a-zA-Z]+\{.*?\}', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def prepare_context(papers: list) -> str:
    blocks = []
    for i, p in enumerate(papers, 1):
        title = clean_text(p["title"])
        abstract = clean_text(p["abstract"])
        blocks.append(f"[Paper {i}]\nTitle: {title}\nAbstract: {abstract}")
    return "\n\n".join(blocks)