-- Save one procedure. Python passes the three values separately from the SQL.
INSERT INTO procedure_chunks (source, content, embedding)
VALUES (%s, %s, %s::vector);
