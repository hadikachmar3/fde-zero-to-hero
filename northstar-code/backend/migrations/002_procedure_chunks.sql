-- * Added in 06.07: the procedures and their vectors, now created by the app itself.
CREATE EXTENSION IF NOT EXISTS vector;

-- IF NOT EXISTS: the table may already be here from 05.11A. The columns are the same.
CREATE TABLE IF NOT EXISTS procedure_chunks (
    source text PRIMARY KEY,
    content text NOT NULL,
    embedding vector(768) NOT NULL
);
