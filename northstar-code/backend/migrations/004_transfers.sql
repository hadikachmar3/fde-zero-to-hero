-- * Added in 07.01: one row per proposed transfer. A person decides later (07.02).
CREATE TABLE IF NOT EXISTS transfers (
    id uuid PRIMARY KEY,
    order_id text NOT NULL,
    line_no integer NOT NULL,
    sku text NOT NULL,
    from_warehouse text NOT NULL,
    to_warehouse text NOT NULL,
    quantity integer NOT NULL CHECK (quantity > 0),
    status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'blocked')),
    reason text,
    created_at timestamptz NOT NULL DEFAULT now(),
    decided_at timestamptz
);
