# tools/tool_research.py
import requests

PUBMED_SEARCH  = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_SUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

def search_medical_research(topic: str, max_results: int = 5) -> dict:
    try:
        # Step 1: Search for paper IDs
        search_params = {
            "db":      "pubmed",
            "term":    topic,
            "retmax":  max_results,
            "retmode": "json",
            "sort":    "relevance"
        }
        search_resp = requests.get(
            PUBMED_SEARCH,
            params=search_params,
            timeout=10
        )
        search_data = search_resp.json()
        ids = search_data.get("esearchresult", {}).get("idlist", [])

        if not ids:
            return {
                "error":  f"No papers found for '{topic}'",
                "status": "failed"
            }

        # Step 2: Get summaries for those IDs
        summary_params = {
            "db":      "pubmed",
            "id":      ",".join(ids),
            "retmode": "json"
        }
        summary_resp = requests.get(
            PUBMED_SUMMARY,
            params=summary_params,
            timeout=10
        )
        summary_data = summary_resp.json()

        papers = []
        for pmid in ids:
            article = summary_data.get("result", {}).get(pmid, {})
            papers.append({
                "pmid":    pmid,
                "title":   article.get("title",  "N/A"),
                "authors": [a.get("name") for a in article.get("authors", [])[:3]],
                "journal": article.get("source", "N/A"),
                "date":    article.get("pubdate","N/A"),
                "link":    f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            })

        return {
            "topic":   topic,
            "count":   len(papers),
            "papers":  papers,
            "source":  "PubMed / NCBI",
            "status":  "success"
        }

    except Exception as e:
        return {"error": str(e), "status": "failed"}


RESEARCH_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search_medical_research",
        "description": "Search PubMed for recent medical research papers and clinical studies",
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": "Medical topic to search e.g. Type 2 Diabetes treatment 2024"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Number of papers to return (default 5)",
                    "default": 5
                }
            },
            "required": ["topic"]
        }
    }
}