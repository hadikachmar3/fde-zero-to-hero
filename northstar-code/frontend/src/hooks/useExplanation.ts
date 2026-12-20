import { useEffect, useState } from "react";
import { explainLine } from "../api/explanation";
import type { AiExplanationResponse } from "../types/explanation";

interface AnswerState {
  answer: AiExplanationResponse | null;
  loading: boolean;
  error: string | null;
}

export function useExplanation(orderId: string | null, lineNo: number | null) {
  const [attempt, setAttempt] = useState(0);
  const [result, setResult] = useState<AnswerState>({ answer: null, loading: false, error: null });

  // * Added in 06.02: call the AI only after the employee presses Explain next steps.
  useEffect(() => {
    if (attempt === 0 || orderId === null || lineNo === null) return;
    const controller = new AbortController();
    setResult({ answer: null, loading: true, error: null });
    explainLine(orderId, lineNo, controller.signal)
      .then((answer) => {
        if (!controller.signal.aborted) setResult({ answer, loading: false, error: null });
      })
      .catch((error: unknown) => {
        if (!controller.signal.aborted) setResult({ answer: null, loading: false,
          error: error instanceof Error ? error.message : "Cannot load the explanation." });
      });
    // Ignore a late answer if the employee selects another line.
    return () => controller.abort();
  }, [attempt, orderId, lineNo]);

  return { ...result, explain: () => setAttempt((current) => current + 1) };
}