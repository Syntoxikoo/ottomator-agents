# Usage Examples for Acoustics Expert Agent

## 1. Ingest Documents

```bash
# Ingest all acoustics documents
python ingest_acoustics_docs.py

# The script will:
# - Clean existing data
# - Process all PDFs, docs, and other files in documents/
# - Generate embeddings
# - Store in Supabase
```

## 2. Run the Expert Agent

```bash
python acoustics_expert_agent.py
```

Example queries:

```
You: What is a Helmholtz resonator?