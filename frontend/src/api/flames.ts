/**
 * Typed API client for the Quantum FLAMES backend.
 */

export interface FlamesResponse {
  tier: string;
  score_pct: number;
  distribution: Record<string, number>;
  shots: number;
}

export interface FlamesError {
  message: string;
  status: number;
}

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function fetchFlames(
  name1: string,
  name2: string
): Promise<FlamesResponse> {
  const res = await fetch(`${BASE_URL}/flames`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name1, name2 }),
  });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      detail = body?.detail ?? detail;
    } catch {
      // ignore JSON parse error
    }
    const err: FlamesError = { message: detail, status: res.status };
    throw err;
  }

  return res.json() as Promise<FlamesResponse>;
}
