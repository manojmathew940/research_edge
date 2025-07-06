"""
OpenAlex metadata harvester.

Step 2: Harvest Metadata from OpenAlex
"""

class OpenAlexHarvester:
    """Harvests battery research metadata from OpenAlex."""
    
    def __init__(self, db_url: str, api_key: str = None):
        self.db_url = db_url
        self.api_key = api_key
    
    def download_snapshot(self, snapshot_date: str):
        """Download OpenAlex snapshot for a specific date."""
        pass
    
    def filter_battery_papers(self, works: list):
        """Filter works for battery research topics."""
        pass
    
    def store_metadata(self, filtered_works: list):
        """Store filtered metadata in Postgres works_raw table."""
        pass
    
    def incremental_update(self, since_date):
        """Perform incremental update since last run."""
        pass 