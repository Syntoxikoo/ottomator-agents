# Acoustics Expert Agent - Semantic Search Setup

This document explains how to use the Supabase-based semantic search system for building an expert acoustics knowledge base.

## Overview

The system provides:
- **Semantic search** over scientific documents using OpenAI embeddings
- **Expert agent** specialized in acoustics and related sciences
- **Supabase integration** using MCP server for database operations
- **Document chunking** with Docling for optimal retrieval

## Architecture

```
Documents (PDFs, DOCX, etc.)
    ↓
Docling Parser
    ↓
Chunks with Metadata
    ↓
OpenAI Embeddings (text-embedding-3-small)
    ↓
Supabase (PostgreSQL + pgvector)
    ↓
Semantic Search (cosine similarity)
    ↓
Expert Agent (GPT-4)
```

## Database Schema

### Tables Created

#### `documents`
Stores the original documents with metadata.

```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

#### `chunks`
Stores document chunks with embeddings for semantic search.

```sql
CREATE TABLE chunks (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id),
    content TEXT NOT NULL,
    embedding vector(1536),
    chunk_index INTEGER NOT NULL,
    metadata JSONB DEFAULT '{}',
    token_count INTEGER,
    created_at TIMESTAMP WITH TIME ZONE
);
```

### Functions Created

#### `match_chunks()`
Performs semantic search using vector similarity.

```sql
CREATE FUNCTION match_chunks(
    query_embedding vector(1536),
    match_count INT DEFAULT 10,
    similarity_threshold FLOAT DEFAULT 0.5
)
RETURNS TABLE (
    chunk_id UUID,
    document_id UUID,
    content TEXT,
    similarity FLOAT,
    metadata JSONB,
    document_title TEXT,
    document_source TEXT
)
```

## Setup Instructions

### 1. Environment Configuration

Ensure your `.env` file has:

```bash
# Supabase Database
DATABASE_URL=postgresql://postgres:password@db.xxx.supabase.co:5432/postgres

# OpenAI API
OPENAI_API_KEY=sk-proj-...
EMBEDDING_MODEL=text-embedding-3-small
LLM_CHOICE=gpt-4o-mini
```

### 2. Database Migration

The database schema has been created using Supabase MCP server with the migration:
- **Migration name**: `create_semantic_search_schema`
- **Tables**: `documents`, `chunks`
- **Functions**: `match_chunks()`
- **Extensions**: `vector`, `uuid-ossp`

### 3. Document Ingestion

#### Prepare Your Documents

Place your documents in the `documents/` folder following this structure:

```
documents/
├── Acoustique/
│   ├── Horn/
│   ├── Lumped Element/
│   └── Viscothermal/
├── Electro-acoustics/
├── machin_learning_for_signal_processing/
├── Non-linear-electroacoustics/
├── Numerical-acoustics/
└── Spatial-audio/
```

Supported formats:
- PDF (`.pdf`)
- Word (`.docx`, `.doc`)
- PowerPoint (`.pptx`, `.ppt`)
- Excel (`.xlsx`, `.xls`)
- HTML (`.html`, `.htm`)
- Markdown (`.md`)
- Text (`.txt`)
- Audio (`.mp3`, `.wav`, `.m4a`, `.flac`) - transcribed via Whisper

#### Run Ingestion

```bash
# Ingest all documents (cleans existing data)
python ingest_acoustics_docs.py

# Append to existing documents
python ingest_acoustics_docs.py --no-clean

# Verbose logging
python ingest_acoustics_docs.py --verbose
```

The ingestion process:
1. Reads documents using Docling
2. Chunks content intelligently (1000 tokens, 200 overlap)
3. Generates embeddings with OpenAI
4. Stores in Supabase with metadata

## Usage

### Using the Acoustics Expert Agent

The expert agent provides an interactive CLI for querying acoustics knowledge:

```bash
python acoustics_expert_agent.py
```

Example conversation:

```
You: What is a Helmholtz resonator?