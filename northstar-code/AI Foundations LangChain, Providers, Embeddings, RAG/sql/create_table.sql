-- Turn on vectors in this database (the pgvector image from 05.10 has them).
CREATE EXTENSION IF NOT EXISTS vector;

-- One row per procedure: its name, its text and its vector (nomic-embed-text gives 768 numbers).
CREATE TABLE IF NOT EXISTS procedure_chunks (
    source text PRIMARY KEY,
    content text NOT NULL,
    embedding vector(3072) NOT NULL
);
