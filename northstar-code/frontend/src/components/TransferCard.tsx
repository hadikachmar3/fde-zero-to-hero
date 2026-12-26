// Purpose: show one proposed transfer in the chat, with the two buttons for a person.
// * Added in 07.03.
import { useEffect, useState } from "react";
import { decideTransfer, loadTransfer } from "../api/transfers";
import type { TransferProposal } from "../types/transfers";

const statusText = {
  pending: "Pending: waiting for a person",
  approved: "Approved (simulation: no stock was moved)",
  rejected: "Rejected",
  blocked: "Blocked by Python",
};

export function TransferCard({ id }: { id: string }) {
  const [proposal, setProposal] = useState<TransferProposal | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // * Read the proposal from Python, so the card always shows its status right now.
  useEffect(() => {
    loadTransfer(id).then(setProposal).catch((e: Error) => setError(e.message));
  }, [id]);

  async function decide(decision: "approve" | "reject") {
    setSaving(true);
    setError(null);
    try {
      setProposal(await decideTransfer(id, decision));
    } catch (e) {
      setError((e as Error).message);
    }
    setSaving(false);
  }

  const button = "cursor-pointer rounded-lg px-4 py-2 text-sm font-semibold disabled:cursor-not-allowed disabled:opacity-50";

  return (
    <div className="mt-3 rounded-xl border border-amber-400 bg-amber-50 p-3 text-sm text-slate-900 dark:border-amber-600 dark:bg-slate-950 dark:text-slate-100">
      {!proposal && !error && <p className="h-24">Loading the proposal…</p>}
      {proposal && (
        <>
          <p className="font-semibold">
            Move {proposal.quantity} × {proposal.sku}: {proposal.from_warehouse} → {proposal.to_warehouse}
          </p>
          <p className="mt-1 text-xs">{statusText[proposal.status]}</p>
          {proposal.reason && <p className="mt-1 text-xs">{proposal.reason}</p>}
          {proposal.status === "pending" && (
            <div className="mt-3 flex gap-2">
              <button type="button" disabled={saving} onClick={() => decide("approve")}
                className={`${button} bg-teal-700 text-white hover:bg-teal-800`}>Approve</button>
              <button type="button" disabled={saving} onClick={() => decide("reject")}
                className={`${button} border border-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800`}>Reject</button>
            </div>
          )}
        </>
      )}
      {error && <p role="alert" className="mt-2 text-rose-700 dark:text-rose-300">{error}</p>}
    </div>
  );
}
