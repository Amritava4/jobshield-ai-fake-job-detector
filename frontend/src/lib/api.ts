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

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function analyzeJob(payload: JobPayload): Promise<JobAnalysis> {
  const response = await fetch(`${API_BASE_URL}/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const detail = await readError(response);
    throw new Error(detail);
  }

  return response.json();
}

async function readError(response: Response): Promise<string> {
  try {
    const body = await response.json();
    if (Array.isArray(body.detail)) {
      return body.detail.map((item: { msg?: string }) => item.msg).filter(Boolean).join(", ");
    }
    if (typeof body.detail === "string") {
      return body.detail;
    }
  } catch {
    return "The analysis service could not process this request.";
  }

  return "The analysis service could not process this request.";
}
