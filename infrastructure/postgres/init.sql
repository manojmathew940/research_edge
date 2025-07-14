-- Battery Literature Database Schema
-- This file runs automatically when PostgreSQL starts for the first time

CREATE TABLE IF NOT EXISTS works_raw (
    id SERIAL PRIMARY KEY,
    openalex_id VARCHAR(255) UNIQUE NOT NULL,
    doi VARCHAR(255),
    title TEXT,
    abstract TEXT,
    publication_date DATE,
    journal_name VARCHAR(500),
    authors JSONB,
    concepts JSONB,
    mesh_terms JSONB,
    citations_count INTEGER DEFAULT 0,
    referenced_works JSONB,
    open_access JSONB,
    primary_location JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create pdf_assets table for tracking downloaded PDFs
CREATE TABLE IF NOT EXISTS pdf_assets (
    id SERIAL PRIMARY KEY,
    openalex_id VARCHAR(255) NOT NULL,
    doi VARCHAR(255),
    s3_uri VARCHAR(1000),
    file_hash VARCHAR(64),
    file_size_bytes BIGINT,
    download_timestamp TIMESTAMP,
    processing_status VARCHAR(50) DEFAULT 'pending',
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (openalex_id) REFERENCES works_raw(openalex_id)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_works_raw_openalex_id ON works_raw(openalex_id);
CREATE INDEX IF NOT EXISTS idx_works_raw_doi ON works_raw(doi);
CREATE INDEX IF NOT EXISTS idx_works_raw_publication_date ON works_raw(publication_date);
CREATE INDEX IF NOT EXISTS idx_pdf_assets_openalex_id ON pdf_assets(openalex_id);
CREATE INDEX IF NOT EXISTS idx_pdf_assets_processing_status ON pdf_assets(processing_status);

-- Create a view for easy querying of papers with PDF status
CREATE VIEW IF NOT EXISTS papers_with_pdf_status AS
SELECT 
    w.openalex_id,
    w.doi,
    w.title,
    w.publication_date,
    w.journal_name,
    w.citations_count,
    p.s3_uri,
    p.processing_status as pdf_status,
    p.download_timestamp
FROM works_raw w
LEFT JOIN pdf_assets p ON w.openalex_id = p.openalex_id;

-- Insert some sample data for testing (optional)
INSERT INTO works_raw (openalex_id, doi, title, abstract, publication_date, journal_name, citations_count) 
VALUES 
    ('W2741809807', '10.1016/j.jpowsour.2023.233123', 'Battery State of Charge Estimation Using Deep Learning', 'This paper presents a novel approach...', '2023-01-15', 'Journal of Power Sources', 45),
    ('W2741809808', '10.1016/j.electacta.2023.142456', 'Lithium-ion Cell Balancing Strategies', 'We propose a new balancing method...', '2023-02-20', 'Electrochimica Acta', 23)
ON CONFLICT (openalex_id) DO NOTHING;

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers to automatically update updated_at
CREATE TRIGGER update_works_raw_updated_at BEFORE UPDATE ON works_raw FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_pdf_assets_updated_at BEFORE UPDATE ON pdf_assets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Grant necessary permissions
GRANT ALL PRIVILEGES ON DATABASE battery_literature TO postgres;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
EOF