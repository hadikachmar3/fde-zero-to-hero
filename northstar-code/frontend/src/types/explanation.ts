export interface SuggestedNextSteps {
  summary: string;
  next_steps: string[];
}

// * Added in 06.06: mirrors ProcedureSource.
export interface ProcedureSource {
  source: string;
  content: string;
  distance: number;
}


export interface AiExplanationResponse {
  explanation: SuggestedNextSteps;
  sources: ProcedureSource[];
  model: string;
}