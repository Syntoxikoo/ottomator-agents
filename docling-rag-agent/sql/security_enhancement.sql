-- Security Enhancement Migration for Semantic Search Tables
-- This migration addresses Supabase security advisories

-- 1. Fix search_path for match_chunks function
CREATE OR REPLACE FUNCTION match_chunks(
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
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
    RETURN QUERY
    SELECT 
        c.id AS chunk_id,
        c.document_id,
        c.content,
        1 - (c.embedding <=> query_embedding) AS similarity,
        c.metadata,
        d.title AS document_title,
        d.source AS document_source
    FROM chunks c
    JOIN documents d ON c.document_id = d.id
    WHERE c.embedding IS NOT NULL
    AND 1 - (c.embedding <=> query_embedding) > similarity_threshold
    ORDER BY c.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- 2. Fix search_path for update_updated_at_column function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER 
SECURITY DEFINER
SET search_path = public
AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 3. Enable Row Level Security (RLS) on tables
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;

-- 4. Create RLS policies for documents table
-- Allow authenticated users to read all documents
CREATE POLICY "Allow read access to all users" ON documents
    FOR SELECT
    USING (true);

-- Allow service_role to insert/update/delete (for ingestion)
CREATE POLICY "Allow service_role full access to documents" ON documents
    FOR ALL
    USING (auth.role() = 'service_role')
    WITH CHECK (auth.role() = 'service_role');

-- 5. Create RLS policies for chunks table
-- Allow authenticated users to read all chunks
CREATE POLICY "Allow read access to all users" ON chunks
    FOR SELECT
    USING (true);

-- Allow service_role to insert/update/delete (for ingestion)
CREATE POLICY "Allow service_role full access to chunks" ON chunks
    FOR ALL
    USING (auth.role() = 'service_role')
    WITH CHECK (auth.role() = 'service_role');

-- 6. Grant necessary permissions
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT SELECT ON documents TO anon, authenticated;
GRANT SELECT ON chunks TO anon, authenticated;
GRANT ALL ON documents TO service_role;
GRANT ALL ON chunks TO service_role;

-- 7. Create index on metadata for better query performance
CREATE INDEX IF NOT EXISTS idx_chunks_metadata ON chunks USING GIN (metadata);

COMMENT ON TABLE documents IS 'Stores scientific documents for semantic search';
COMMENT ON TABLE chunks IS 'Stores document chunks with embeddings for vector similarity search';
COMMENT ON FUNCTION match_chunks IS 'Performs semantic search using vector similarity';
