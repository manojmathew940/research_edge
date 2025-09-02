"""
OpenAlex API client functions for fetching academic paper data.
Focuses on battery research papers for the GraphRAG pipeline.
"""

import requests
import time
import logging
from typing import Dict, List, Optional, Any
from urllib.parse import urlencode

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# OpenAlex API configuration
OPENALEX_BASE_URL = "https://api.openalex.org"
REQUEST_DELAY = 0.1


def make_request(endpoint: str, params: Dict[str, Any] = None) -> Optional[Dict]:
    if params is None:
        params = {}

    # Add polite email header
    headers = {"User-Agent": f"Battery Research Pipeline (mailto:{DEFAULT_EMAIL})"}

    # Build URL
    url = f"{OPENALEX_BASE_URL}{endpoint}"
    if params:
        url += "?" + urlencode(params)

    try:
        logger.info(f"Making request to: {url}")
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()

        # Be polite - small delay between requests
        time.sleep(REQUEST_DELAY)

        return response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Request failed: {e}")
        return None


def search_papers(
    query: str, limit: int = 10, filters: Dict[str, str] = None
) -> Optional[List[Dict]]:
    """
    Search for papers using OpenAlex API.

    Args:
        query: Search query string
        limit: Maximum number of results (default 10)
        filters: Additional filters (publication_year, type, etc.)

    Returns:
        List of paper objects or None if failed
    """
    params = {
        "search": query,
        "per-page": min(limit, 200),  # OpenAlex max is 200 per page
        "sort": "cited_by_count:desc",  # Sort by most cited first
    }

    # Add filters if provided
    if filters:
        for key, value in filters.items():
            params[key] = value

    response = make_request("/works", params)

    if response and "results" in response:
        papers = response["results"]
        logger.info(f"Found {len(papers)} papers for query: '{query}'")
        return papers

    return None


def search_battery_papers(
    limit: int = 50, year_range: str = None
) -> Optional[List[Dict]]:
    """
    Search specifically for battery research papers.

    Args:
        limit: Maximum number of results
        year_range: Year filter (e.g., "2020-2024")

    Returns:
        List of battery-related papers
    """
    # Battery-focused search query
    query = 'battery OR lithium-ion OR "state of charge" OR "battery management" OR "cell balancing"'

    filters = {
        "type": "article",  # Only research articles
        "is_oa": "true",  # Only open access papers
    }

    if year_range:
        filters["publication_year"] = year_range

    return search_papers(query, limit, filters)


def search_papers_by_topic(topic: str, limit: int = 25) -> Optional[List[Dict]]:
    """
    Search for papers by specific battery topic.

    Args:
        topic: Specific topic ("state of charge", "battery balancing", etc.)
        limit: Maximum number of results

    Returns:
        List of papers on the topic
    """
    # Topic-specific queries
    topic_queries = {
        "state_of_charge": '"state of charge" OR "SOC estimation" OR "charge estimation"',
        "state_of_health": '"state of health" OR "SOH" OR "battery degradation"',
        "cell_balancing": '"cell balancing" OR "battery balancing" OR "equalization"',
        "battery_management": '"battery management system" OR "BMS" OR "battery controller"',
        "thermal_management": '"thermal management" OR "battery cooling" OR "temperature control"',
    }

    query = topic_queries.get(topic.lower(), topic)

    filters = {"type": "article", "is_oa": "true"}

    return search_papers(query, limit, filters)


def get_recent_papers(days: int = 30, limit: int = 20) -> Optional[List[Dict]]:
    """
    Get recently published battery papers.

    Args:
        days: Look back this many days
        limit: Maximum number of results

    Returns:
        List of recent papers
    """
    from datetime import datetime, timedelta

    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    query = "battery OR lithium-ion"
    filters = {
        "type": "article",
        "from_publication_date": start_date.strftime("%Y-%m-%d"),
        "to_publication_date": end_date.strftime("%Y-%m-%d"),
    }

    return search_papers(query, limit, filters)


def get_highly_cited_papers(
    min_citations: int = 100, limit: int = 20
) -> Optional[List[Dict]]:
    """
    Get highly cited battery papers.

    Args:
        min_citations: Minimum citation count
        limit: Maximum number of results

    Returns:
        List of highly cited papers
    """
    query = "battery OR lithium-ion"
    filters = {"type": "article", "cited_by_count": f">={min_citations}"}

    return search_papers(query, limit, filters)


def get_papers_by_author(author_name: str, limit: int = 10) -> Optional[List[Dict]]:
    """
    Get papers by a specific author.

    Args:
        author_name: Author's name
        limit: Maximum number of results

    Returns:
        List of papers by the author
    """
    query = f'author:"{author_name}"'

    return search_papers(query, limit)


def get_papers_by_institution(
    institution_name: str, limit: int = 15
) -> Optional[List[Dict]]:
    """
    Get papers from a specific institution.

    Args:
        institution_name: Institution name
        limit: Maximum number of results

    Returns:
        List of papers from the institution
    """
    query = f'institutions.display_name:"{institution_name}"'

    return search_papers(query, limit)


def print_paper_summary(paper: Dict) -> None:
    """
    Print a nice summary of a paper.

    Args:
        paper: Paper object from OpenAlex
    """
    title = paper.get("title", "No title")
    authors = paper.get("authorships", [])
    author_names = [
        auth.get("author", {}).get("display_name", "Unknown") for auth in authors[:3]
    ]
    citations = paper.get("cited_by_count", 0)
    year = paper.get("publication_year", "Unknown")
    doi = paper.get("doi", "No DOI")
    openalex_id = paper.get("id", "").split("/")[-1] if paper.get("id") else "Unknown"

    print(f"\n📄 {title}")
    print(f"   Authors: {', '.join(author_names)}")
    if len(authors) > 3:
        print(f"   ... and {len(authors) - 3} more authors")
    print(f"   Year: {year} | Citations: {citations}")
    print(f"   DOI: {doi}")
    print(f"   OpenAlex ID: {openalex_id}")


def print_papers_summary(papers: List[Dict]) -> None:
    """
    Print a summary of multiple papers.

    Args:
        papers: List of paper objects
    """
    if not papers:
        print("No papers found.")
        return

    print(f"\n🔍 Found {len(papers)} papers:")
    print("=" * 60)

    for i, paper in enumerate(papers, 1):
        print(f"\n{i}.", end="")
        print_paper_summary(paper)


if __name__ == "__main__":
    # Test the functions when run directly
    print("🧪 Testing OpenAlex API Functions")
    print("=" * 50)

    # Test 1: Search for battery papers
    print("\n1. Searching for battery papers...")
    battery_papers = search_battery_papers(limit=5)
    if battery_papers:
        print_papers_summary(battery_papers)

    # Test 2: Search by specific topic
    print("\n2. Searching for state of charge papers...")
    soc_papers = search_papers_by_topic("state_of_charge", limit=3)
    if soc_papers:
        print_papers_summary(soc_papers)

    # Test 3: Get highly cited papers
    print("\n3. Getting highly cited papers...")
    cited_papers = get_highly_cited_papers(min_citations=50, limit=3)
    if cited_papers:
        print_papers_summary(cited_papers)

    print("\n✅ OpenAlex API testing complete!")
