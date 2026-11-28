// Purpose: describe the connection state and message displayed by one service card.
export interface ServiceCheck {
  state: "checking" | "healthy" | "unavailable";
  description: string;
}
