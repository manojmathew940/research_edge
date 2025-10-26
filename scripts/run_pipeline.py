#!/usr/bin/env python3
"""
Pipeline runner for Battery Literature GraphRAG Pipeline.

This script orchestrates the complete pipeline execution
from OpenAlex harvesting to GraphRAG service deployment.
"""

import click
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional

from src.pipeline.openalex.ingester import OpenAlexIngester

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@click.group()
def cli():
    """Battery Literature GraphRAG Pipeline CLI."""
    pass


@cli.command()
@click.option("--topic", required=True, help='Research topic (e.g., "state_of_charge")')
@click.option("--date-range", default=None, help='Date range (e.g., "2020-2024")')
@click.option("--max-papers", default=100, help="Maximum papers to fetch")
@click.option("--oa-only/--no-oa-only", default=True, help="Open access papers only")
@click.option("--fetch-pdfs", is_flag=True, help="Download PDFs")
def harvest(topic, date_range, max_papers, oa_only, fetch_pdfs):
    """Harvest metadata from OpenAlex."""
    logger.info(f"Starting OpenAlex ingestion for topic: {topic}")

    ingester = OpenAlexIngester()
    stats = ingester.ingest_papers_by_topic(
        topic=topic,
        date_range=date_range,
        max_papers=max_papers,
        is_oa=oa_only,
        fetch_pdfs=fetch_pdfs,
    )

    click.echo(f"\n✓ Fetched: {stats['fetched']} papers")
    click.echo(f"✓ Inserted: {stats['inserted']} papers")
    click.echo(f"✓ Skipped: {stats['skipped']} papers")
    click.echo(f"✓ PDFs Downloaded: {stats['pdfs_downloaded']} papers")


@cli.command()
def download_pdfs():
    """Download open-access PDFs."""
    print("TODO: Implement PDF downloading")


@cli.command()
def parse_pdfs():
    """Parse PDFs with GROBID."""
    print("TODO: Implement PDF parsing")


@cli.command()
def build_index():
    """Build search index."""
    print("TODO: Implement search index building")


@cli.command()
def build_graph():
    """Build knowledge graph."""
    print("TODO: Implement knowledge graph building")


@cli.command()
def serve():
    """Start the GraphRAG API server."""
    print("TODO: Implement API server")


if __name__ == "__main__":
    cli()
