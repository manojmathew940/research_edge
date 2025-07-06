"""
GROBID PDF parser.

Step 4: Parse and Structure Text
"""

class GrobidParser:
    """Parses PDFs using GROBID service."""
    
    def __init__(self, grobid_url: str, s3_bucket: str):
        self.grobid_url = grobid_url
        self.s3_bucket = s3_bucket
        
    def parse_pdf(self, pdf_path: str):
        """Parse PDF using GROBID and extract structured data."""
        pass
    
    def extract_sections(self, grobid_xml: str):
        """Extract title, abstract, sections, figures from GROBID XML."""
        pass
    
    def export_to_json(self, parsed_data: dict, doi: str):
        """Export parsed data as JSON and upload to S3."""
        pass 