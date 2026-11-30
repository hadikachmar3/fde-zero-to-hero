-- Purpose: create the pilot's three business tables, with their keys and rules.
-- app.migrate runs this numbered file once and records its name in schema_migrations.
-- Calculated values such as shortage are not stored: the API calculates them.

-- One row per order (the order "header").
CREATE TABLE orders (
    order_id    text PRIMARY KEY,
    status      text NOT NULL CHECK (status IN ('open', 'closed')),
    order_as_of timestamptz NOT NULL
);

-- One row per product line of an order. Two columns together identify a line.
CREATE TABLE order_lines (
    -- Foreign key: every line must belong to an existing order.
    order_id      text NOT NULL REFERENCES orders (order_id),
    line_no       integer NOT NULL CHECK (line_no > 0),
    sku           text NOT NULL,
    warehouse_id  text NOT NULL,
    requested_qty integer NOT NULL CHECK (requested_qty > 0),
    PRIMARY KEY (order_id, line_no)
);

-- One stock record per product in each warehouse.
-- Quantities and times may be missing: we keep the row and list its problems in data_issues.
CREATE TABLE inventory_records (
    sku          text NOT NULL,
    warehouse_id text NOT NULL,
    on_hand      integer,
    reserved     integer,
    stock_as_of  timestamptz,
    received_at  timestamptz NOT NULL,
    data_issues  text[] NOT NULL DEFAULT '{}',
    PRIMARY KEY (sku, warehouse_id)
);
