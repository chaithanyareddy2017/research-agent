import requests
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2005/Atom}"

def fetch_papers(topic: str, max_results: int = 3) -> list:
    response = requests.get(
        "https://export.arxiv.org/api/query",
        params={
            "search_query": f"all:{topic}",
            "max_results": max_results,
            "sortBy": "relevance",       # changed from submittedDate
            "sortOrder": "descending"
        }
    )
    response.raise_for_status()
    root = ET.fromstring(response.text)
    papers = []
    for entry in root.findall(f"{NS}entry"):
        title = entry.find(f"{NS}title").text.strip()
        abstract = entry.find(f"{NS}summary").text.strip()
        papers.append({"title": title, "abstract": abstract})
    return papers