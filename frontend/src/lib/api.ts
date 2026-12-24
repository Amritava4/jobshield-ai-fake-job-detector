export type RiskLevel = "LOW" | "MEDIUM" | "HIGH";

export type JobPayload = {
  title: string;
  description: string;
  company?: string;
  email?: string;
  location?: string;
};

export type JobAnalysis = {
  score: number;
  risk: RiskLevel;
  flags: string[];
  explanation: string;
  ml_confidence: number;
  heuristic_penalty: number;
};

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000").replace(/\/+$/, "");
const REQUEST_TIMEOUT_MS = 90_000;
const MAX_ATTEMPTS = 2;

export async function analyzeJob(payload: JobPayload): Promise<JobAnalysis> {
  let lastError: unknown;

  for (let attempt = 1; attempt <= MAX_ATTEMPTS; attempt += 1) {
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

    try {
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: controller.signal,
      });

      if (!response.ok) throw new Error(await readError(response));
      return await response.json();
    } catch (error) {
      lastError = error;
      if (attempt < MAX_ATTEMPTS && (error instanceof TypeError || (error instanceof DOMException && error.name === "AbortError"))) {
        continue;
      }
      if (error instanceof DOMException && error.name === "AbortError") {
        throw new Error("The analysis service took too long to wake up. Please try again.");
      }
      if (error instanceof TypeError) {
        throw new Error("Could not reach the analysis service. It may be waking from sleep; please try again shortly.");
      }
      throw error;
    } finally {
      window.clearTimeout(timeout);
    }
  }

  throw lastError instanceof Error ? lastError : new Error("The analysis service could not process this request.");
}

async function readError(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (Array.isArray(body.detail)) {
      return body.detail.map((item: { msg?: string }) => item.msg).filter(Boolean).join(", ");
    }
    if (typeof body.detail === "string") return body.detail;
  } catch {
    return "The analysis service could not process this request.";
  }
  return "The analysis service could not process this request.";
}
