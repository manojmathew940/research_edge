"""
PDF downloader for open-access papers.

Step 3: Acquire PDFs (Open-Access First)
"""

class PDFDownloader:
    """Downloads and stores open-access PDFs."""
    
    def __init__(self, s3_bucket: str, aws_region: str = "us-east-1"):
        self.s3_bucket = s3_bucket
        self.aws_region = aws_region
        
    def resolve_oa_link(self, doi: str, email: str):
        """Resolve open-access PDF link using Unpaywall API."""
        pass
    
    def download_pdf(self, url: str, doi: str):
        """Download PDF and upload to S3."""
        pass
    
    def upload_to_s3(self, filepath: str, s3_key: str):
        """Upload PDF to S3 with Glacier storage class."""
        pass 