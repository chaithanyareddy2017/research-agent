import requests
import xml.etree.ElementTree as ET
import sys

NS = "{http://www.w3.org/2005/Atom}"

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

def parse_papers(raw_xml):
    root = ET.fromstring(raw_xml)
    papers = []

    for entry in root.findall(f"{NS}entry"):
        title = entry.find(f"{NS}title").text.strip()
        abstract = entry.find(f"{NS}summary").text.strip()
        papers.append({"title": title, "abstract": abstract})

    return papers

topic = sys.argv[1] if len(sys.argv) > 1 else "reinforcement learning"
raw = fetch_raw(topic)
papers = parse_papers(raw)

for i, paper in enumerate(papers, 1):
    print(f"\n--- Paper {i} ---")
    print(f"TITLE: {paper['title']}")
    print(f"ABSTRACT: {paper['abstract'][:300]}...")