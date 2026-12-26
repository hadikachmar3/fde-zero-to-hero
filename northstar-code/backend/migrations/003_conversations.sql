-- * Added in 06.10: one conversation about one order line.
-- No foreign key to orders: importing new CSV files replaces the orders, and the chats must stay.
CREATE TABLE IF NOT EXISTS conversations (
    id uuid PRIMARY KEY,
    order_id text NOT NULL,
    line_no integer NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- * One row per exchange: the question and the complete reply, so we never save half of one.
CREATE TABLE IF NOT EXISTS chat_turns (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id uuid NOT NULL REFERENCES conversations (id) ON DELETE CASCADE,
    question text NOT NULL,
    reply jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
