# Battery Literature GraphRAG Pipeline

A comprehensive pipeline for battery research literature processing, knowledge graph construction, and domain-aware chatbot powered by GraphRAG.

## Project Structure

```
battery-literature-graphrag/
├── src/                           # Main source code
│   ├── pipeline/                  # Data processing pipelines
│   ├── models/                    # ML models and embeddings
│   ├── utils/                     # Utility functions
│   ├── evaluation/                # Evaluation and testing
│   └── services/                  # API services and microservices
├── infrastructure/                # Infrastructure as Code
├── config/                        # Configuration files
├── data/                          # Local data storage
├── docs/                          # Documentation
├── tests/                         # Test suites
└── scripts/                       # Utility scripts
```

## Components Overview

### 1. Prerequisites & Infrastructure
- Python 3.10+, Docker, Git
- AWS S3 storage, optional GPU inference
- Neo4j (graph DB), Weaviate (vector store), Postgres (metadata), GROBID (PDF parser)

### 2. Data Pipeline
- **Harvest Metadata**: OpenAlex API integration and filtering
- **PDF Acquisition**: Open-access paper download and S3 storage
- **Text Processing**: GROBID parsing and structure extraction
- **Hybrid Search**: Weaviate indexing with BM25 and dense embeddings
- **Knowledge Graph**: Neo4j construction with SciSpaCy NER

### 3. GraphRAG Service
- Entity linking and graph traversal
- Hybrid retrieval with MMR re-ranking
- LLM integration (Llama-3-70B or GPT-4o)
- Citation-aware response generation

### 4. Automation & Monitoring
- Dagster orchestration
- Prometheus/Grafana monitoring
- PagerDuty alerting
- Evaluation benchmarking

## Getting Started

1. Clone the repository
2. Set up the infrastructure using Docker Compose
3. Configure your AWS credentials and API keys
4. Run the initial data pipeline
5. Start the GraphRAG service

## License

[Your License Here] 