import sys
import os
import json
from datetime import datetime

from fetcher import fetch_papers
from cleaner import prepare_context
from agent import draft_summary, critique_draft, revise_summary

def run(topic: str):
    print(f"\n Topic: {topic}")

    print("Fetching papers from arXiv...")
    papers = fetch_papers(topic, max_results=3)
    print(f"Fetched {len(papers)} papers\n")

    context = prepare_context(papers)

    print("Step 1: Drafting summary...")
    draft = draft_summary(context)
    print("=" * 50)
    print("DRAFT SUMMARY")
    print("=" * 50)
    print(draft)

    print("\nStep 2: Critiquing draft...")
    critique = critique_draft(context, draft)
    print("=" * 50)
    print("CRITIQUE")
    print("=" * 50)
    print(critique)

    print("\nStep 3: Revising summary...")
    final = revise_summary(draft, critique)
    print("=" * 50)
    print("FINAL SUMMARY")
    print("=" * 50)
    print(final)

    # Save to output folder
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = topic.replace(" ", "_")
    path = f"output/{slug}_{timestamp}.json"

    with open(path, "w") as f:
        json.dump({
            "topic": topic,
            "papers": papers,
            "draft": draft,
            "critique": critique,
            "final_summary": final
        }, f, indent=2)

    print(f"\nSaved to {path}")

if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "reinforcement learning"
    run(topic)