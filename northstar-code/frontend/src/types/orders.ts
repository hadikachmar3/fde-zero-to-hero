// Purpose: describe the JSON we receive from the Python API.
// TypeScript describes the expected fields; the API validates responses with Pydantic.
export interface InvestigationResponse {
  order_id: string;
  line_no: number;
  sku: string;
  warehouse_id: string;
  requested_qty: number;
  order_as_of: string;
  on_hand: number | null;
  reserved: number | null;
  stock_as_of: string | null;
  available_qty: number | null;
  shortage_qty: number | null;
  evaluated_at: string;
  state: "shortage" | "covered" | "needs_review";
  reason: string | null;
}

// * Added in 03.01: mirrors OrderLineListResponse in backend/app/schemas.py.
export interface OrderLineListResponse {
  items: InvestigationResponse[];
  total: number;
  limit: number;
  offset: number;
  evaluated_at: string;
}
