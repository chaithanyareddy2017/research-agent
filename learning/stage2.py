import requests
import sys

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

topic = sys.argv[1]   # reads whatever the user typed after the filename
raw = fetch_raw(topic)
print(raw[:2000])