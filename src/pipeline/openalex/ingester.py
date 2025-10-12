"""
OpenAlex metadata ingester.
Fetches papers from OpenAlex and stores them in PostgreSQL.
"""

import logging
from typing import Optional, List, Dict
from datetime import datetime

from src.openalex.client import get_papers_by_topic
from src.database.connection import execute_query

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OpenAlexIngester:
    """Ingests battery research metadata from OpenAlex and stores in PostgreSQL."""

    def __init__(self):
        """Initialize the ingester."""
        pass

    def ingest_papers_by_topic(
        self,
        topic: str,
        date_range: str = "last_30_days",
        max_papers: int = 1000,
        is_oa: bool = True,
        skip_existing: bool = True,
    ) -> Dict[str, int]:
        """
        Ingest papers for a topic and store in database.

        Args:
            topic: Battery topic or custom search term
            date_range: Date range filter (e.g., "2020-2024", "last_30_days")
            max_papers: Maximum number of papers to retrieve
            is_oa: If True, only return open access papers
            skip_existing: If True, skip papers already in database

        Returns:
            Dict with statistics: {"fetched": 100, "inserted": 85, "skipped": 15}
        """
        logger.info(
            f"Starting ingestion for topic '{topic}' with date range '{date_range}'"
        )

        # Step 1: Fetch papers from OpenAlex
        papers = get_papers_by_topic(topic, date_range, max_papers, is_oa)

        if not papers:
            logger.warning("No papers found from OpenAlex")
            return {"fetched": 0, "inserted": 0, "skipped": 0}

        logger.info(f"Fetched {len(papers)} papers from OpenAlex")

        # Step 2: Insert papers into database
        inserted_count = 0
        skipped_count = 0

        for paper in papers:
            if self._insert_paper(paper, skip_existing):
                inserted_count += 1
            else:
                skipped_count += 1

        stats = {
            "fetched": len(papers),
            "inserted": inserted_count,
            "skipped": skipped_count,
        }

        logger.info(f"Ingestion complete: {stats}")
        return stats

    def _insert_paper(self, paper: Dict, skip_existing: bool = True) -> bool:
        """
        Insert a single paper into the works_raw table.

        Args:
            paper: OpenAlex paper object
            skip_existing: If True, skip if paper already exists

        Returns:
            True if inserted, False if skipped
        """
        openalex_id = paper.get("id", "").replace("https://openalex.org/", "")

        if not openalex_id:
            logger.warning("Paper missing OpenAlex ID, skipping")
            return False

        # Check if paper already exists
        if skip_existing:
            check_query = "SELECT 1 FROM works_raw WHERE openalex_id = %s"
            existing = execute_query(check_query, (openalex_id,))
            if existing:
                logger.debug(f"Paper {openalex_id} already exists, skipping")
                return False

        # Insert paper
        insert_query = """
            INSERT INTO works_raw (
                openalex_id, doi, title, abstract, publication_date,
                journal_name, authors, concepts, citations_count, open_access
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        # Extract and transform data
        doi = paper.get("doi")
        title = paper.get("title") or paper.get("display_name")
        abstract = self._extract_abstract(paper)
        pub_date = paper.get("publication_date")
        journal_name = self._extract_journal_name(paper)
        authors = paper.get("authorships", [])
        concepts = paper.get("concepts", [])
        citations_count = paper.get("cited_by_count", 0)
        open_access = paper.get("open_access", {})

        try:
            execute_query(
                insert_query,
                (
                    openalex_id,
                    doi,
                    title,
                    abstract,
                    pub_date,
                    journal_name,
                    authors,
                    concepts,
                    citations_count,
                    open_access,
                ),
            )
            logger.debug(f"Inserted paper {openalex_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to insert paper {openalex_id}: {e}")
            return False

    def _extract_abstract(self, paper: Dict) -> Optional[str]:
        """Extract abstract from OpenAlex paper object."""
        abstract_index = paper.get("abstract_inverted_index")
        if not abstract_index:
            return None

        # Reconstruct abstract from inverted index
        words = [""] * (
            max(max(positions) for positions in abstract_index.values()) + 1
        )
        for word, positions in abstract_index.items():
            for pos in positions:
                words[pos] = word

        return " ".join(words).strip()

    def _extract_journal_name(self, paper: Dict) -> Optional[str]:
        """Extract journal name from OpenAlex paper object."""
        primary_location = paper.get("primary_location", {})
        if primary_location and primary_location.get("source"):
            return primary_location["source"].get("display_name")

        host_venue = paper.get("host_venue", {})
        if host_venue:
            return host_venue.get("display_name")

        return None


if __name__ == "__main__":
    # Simple test of the ingester
    ingester = OpenAlexIngester()

    # Test with a small batch
    stats = ingester.ingest_papers_by_topic(
        topic="state_of_charge", date_range="2024", max_papers=10, is_oa=True
    )

    print(f"\n✅ Ingestion Results:")
    print(f"   Fetched: {stats['fetched']} papers")
    print(f"   Inserted: {stats['inserted']} papers")
    print(f"   Skipped: {stats['skipped']} papers")
    print("\n🔍 Check your database to see the new papers!")
