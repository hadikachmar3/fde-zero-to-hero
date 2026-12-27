// Purpose: read one proposed transfer, and send a person's decision.
// * Added in 07.03.
import type { TransferProposal } from "../types/transfers";
import { callApi } from "./client";
export async function loadTransfer(id: string): Promise<TransferProposal> {
  const response = await callApi(`/api/v1/transfers/${id}`);
  if (!response.ok)
    throw new Error(`Cannot load the proposal (HTTP ${response.status}).`);
  return response.json();
}
export async function decideTransfer(
  id: string,
  decision: "approve" | "reject",
): Promise<TransferProposal> {
  const response = await callApi(`/api/v1/transfers/${id}/decision`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision }),
  });
  if (response.status === 409)
    throw new Error("Somebody already decided. Refresh the page.");
  if (!response.ok)
    throw new Error(`Cannot save the decision (HTTP ${response.status}).`);
  return response.json();
}
