-- * The three procedures closest to the question. <=> is the cosine distance: smaller = closer.
SELECT source, content, embedding <=> %s::vector AS distance
FROM procedure_chunks
ORDER BY distance
LIMIT 3;
