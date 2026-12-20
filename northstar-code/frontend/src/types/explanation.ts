export interface SuggestedNextSteps {
  summary: string;
  next_steps: string[];
}

export interface AiExplanationResponse {
  explanation: SuggestedNextSteps;
  sources: string[];
  model: string;
}