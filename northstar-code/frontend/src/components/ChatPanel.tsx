// Purpose: the prepared chat panel. In the lecture we explain the Python side, not this markup.
// * Added in 06.09.
import { useEffect, useRef, useState } from "react";
import type { SubmitEvent } from "react";
import { useChat } from "../hooks/useChat";
import type { InvestigationResponse } from "../types/orders";
import { TransferCard } from "./TransferCard";

export function ChatPanel({ line }: { line: InvestigationResponse | null }) {
  const chat = useChat(line?.order_id ?? null, line?.line_no ?? null);
  const [question, setQuestion] = useState("");
  const log = useRef<HTMLDivElement | null>(null);
  // * Keep the newest turn visible as replies arrive.
  useEffect(() => {
    if (log.current) log.current.scrollTop = log.current.scrollHeight;
  }, [chat.turns.length, chat.loading]);
  const button =
    "cursor-pointer rounded-lg bg-teal-700 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50";
  async function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = question.trim();
    if (text && (await chat.send(text))) setQuestion("");
  }
  return (
    <section
      className="rounded-2xl border border-teal-300 bg-white p-5 dark:border-teal-800 dark:bg-slate-900"
      aria-label="Order assistant"
      aria-busy={chat.loading}
    >
      <header className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Order assistant
          </h2>
          <p className="mt-1 text-xs">
            {line
              ? `Order ${line.order_id} / line ${line.line_no}`
              : "Choose View evidence to start."}
          </p>
        </div>
        <button
          type="button"
          className="cursor-pointer text-xs underline disabled:opacity-50"
          onClick={() => {
            chat.reset();
            setQuestion("");
          }}
          disabled={chat.loading}
        >
          New chat
        </button>
      </header>
      <div
        ref={log}
        className="mt-4 max-h-136 space-y-4 overflow-y-auto"
        role="log"
        aria-live="polite"
        aria-relevant="additions"
      >
        {chat.turns.length === 0 && !chat.loading && (
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Ask about this line, then ask a follow-up. Open the sources to check
            the answer.
          </p>
        )}

        {chat.turns.map((turn, index) => (
          <div key={index} className="space-y-2">
            <p className="ml-6 whitespace-pre-wrap rounded-xl bg-sky-100 p-3 text-sm text-slate-900 dark:bg-sky-950 dark:text-sky-100">
              <strong>You:</strong> {turn.question}
            </p>
            <div className="mr-2 rounded-xl border border-slate-200 p-3 text-sm dark:border-slate-700">
              <p className="whitespace-pre-wrap">
                <strong>Assistant:</strong> {turn.reply.answer.summary}
              </p>
              {!!turn.reply.answer.next_steps.length && (
                <ul className="mt-2 list-disc space-y-1 pl-5">
                  {turn.reply.answer.next_steps.map((step, i) => (
                    <li key={i}>{step}</li>
                  ))}
                </ul>
              )}
              <p className="mt-3 text-xs text-slate-600 dark:text-slate-400">
                Stock checked for this reply:{" "}
                {turn.reply.finding.available_qty ?? "unknown"} available ·{" "}
                {turn.reply.finding.shortage_qty ?? "unknown"} short
              </p>
              {turn.reply.sources.map((source) => (
                <details key={source.source} className="mt-2">
                  <summary className="cursor-pointer text-xs font-medium text-teal-700 dark:text-teal-300">
                    {source.source} · distance {source.distance.toFixed(3)}
                  </summary>
                  <p className="mt-2 whitespace-pre-wrap text-xs leading-5">
                    {source.content}
                  </p>
                </details>
              ))}
               {/* * Added in 07.03: a proposed transfer gets its own card. */}
              {turn.reply.proposal_id && (
                <TransferCard id={turn.reply.proposal_id} />
              )}
              {/* * Changed in 07.03: a proposal has no search, so there is nothing to show. */}
              {turn.reply.retrieval_question && (
                <details className="mt-2 text-xs text-slate-600 dark:text-slate-400">
                  <summary className="cursor-pointer">
                    What we searched for
                  </summary>
                  <p className="mt-1">{turn.reply.retrieval_question}</p>
                </details>
              )}

            </div>
          </div>
        ))}
        {chat.pending && (
          <p className="ml-6 rounded-xl bg-sky-100 p-3 text-sm dark:bg-sky-950">
            You: {chat.pending}
          </p>
        )}
        {chat.loading && (
          <p className="text-sm">
            {chat.pending
              ? "Checking the evidence…"
              : "Loading the saved chat…"}
          </p>
        )}
      </div>
      {chat.error && (
        <p
          role="alert"
          className="mt-3 text-sm text-rose-700 dark:text-rose-300"
        >
          {chat.error}
        </p>
      )}
      <form className="mt-4 space-y-2" onSubmit={submit}>
        <label className="block text-sm font-medium" htmlFor="chat-question">
          Your message
        </label>
        <textarea
          id="chat-question"
          rows={3}
          maxLength={500}
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          disabled={!line || chat.loading}
          placeholder="What should I check next?"
          className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm dark:border-slate-600 dark:bg-slate-950"
        />
        <button
          type="submit"
          className={button}
          disabled={!line || chat.loading || !question.trim()}
        >
          Send message
        </button>
      </form>
      <p className="mt-3 text-xs text-slate-600 dark:text-slate-400">
        The conversation is saved. The assistant reads the last 4 exchanges.
        Check sources before acting.
      </p>
    </section>
  );
}
