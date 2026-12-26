// Purpose: describe one proposed stock transfer.
// * Added in 07.03: mirrors TransferProposal in backend/app/transfer_schemas.py.
export interface TransferProposal {
  id: string;
  order_id: string;
  line_no: number;
  sku: string;
  from_warehouse: string;
  to_warehouse: string;
  quantity: number;
  status: "pending" | "approved" | "rejected" | "blocked";
  reason: string | null;
  created_at: string;
  decided_at: string | null;
}
