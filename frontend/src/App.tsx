import { AlertTriangle, CheckCircle2, Loader2, Mail, Radar, Shield, Sparkles } from "lucide-react";
import { FormEvent, useMemo, useState } from "react";
import { JobAnalysis, JobPayload, analyzeJob } from "./lib/api";

const initialForm: JobPayload = {
  title: "",
  company: "",
  email: "",
  location: "",
  description: "",
};

const riskStyles = {
  LOW: "border-emerald-200 bg-emerald-50 text-emerald-800",
  MEDIUM: "border-amber-200 bg-amber-50 text-amber-800",
  HIGH: "border-rose-200 bg-rose-50 text-rose-800",
};

export default function App() {
  const [form, setForm] = useState<JobPayload>(initialForm);
  const [analysis, setAnalysis] = useState<JobAnalysis | null>(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const canSubmit = useMemo(
    () => form.title.trim().length >= 2 && form.description.trim().length >= 20 && !isLoading,
    [form.description, form.title, isLoading],
  );

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setAnalysis(null);

    if (!canSubmit) {
      setError("Add a job title and a description with enough detail to analyze.");
      return;
    }

    setIsLoading(true);
    try {
      const result = await analyzeJob({
        ...form,
        title: form.title.trim(),
        description: form.description.trim(),
      });
      setAnalysis(result);
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : "Network failure. Try again in a moment.");
    } finally {
      setIsLoading(false);
    }
  }

  function updateField(field: keyof JobPayload, value: string) {
    setForm((current) => ({ ...current, [field]: value }));
  }

  return (
    <main className="min-h-screen bg-zinc-50 text-zinc-950">
      <section className="border-b border-zinc-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-5 py-8 sm:px-8 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="grid h-11 w-11 place-items-center rounded-md bg-zinc-950 text-white">
                <Shield size={24} />
              </div>
              <div>
                <p className="text-sm font-semibold uppercase tracking-wide text-zinc-500">JobShield AI</p>
                <h1 className="text-3xl font-semibold text-zinc-950 sm:text-4xl">Fake Job Posting Detector</h1>
              </div>
            </div>
          </div>
          <div className="grid gap-2 text-sm text-zinc-600 sm:grid-cols-3 lg:min-w-[520px]">
            <Metric icon={<Radar size={16} />} label="Hybrid scoring" />
            <Metric icon={<Sparkles size={16} />} label="Explainable flags" />
            <Metric icon={<Mail size={16} />} label="Domain checks" />
          </div>
        </div>
      </section>

      <section className="mx-auto grid max-w-7xl gap-6 px-5 py-6 sm:px-8 lg:grid-cols-[minmax(0,1fr)_420px]">
        <form onSubmit={handleSubmit} className="rounded-lg border border-zinc-200 bg-white p-5 shadow-sm">
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Job title" value={form.title} onChange={(value) => updateField("title", value)} required />
            <Field label="Company" value={form.company ?? ""} onChange={(value) => updateField("company", value)} />
            <Field label="Recruiter email" value={form.email ?? ""} onChange={(value) => updateField("email", value)} />
            <Field label="Location" value={form.location ?? ""} onChange={(value) => updateField("location", value)} />
          </div>
          <label className="mt-4 block">
            <span className="text-sm font-medium text-zinc-800">Job description</span>
            <textarea
              value={form.description}
              onChange={(event) => updateField("description", event.target.value)}
              rows={14}
              className="mt-2 w-full resize-none rounded-md border border-zinc-300 bg-white px-3 py-3 text-sm outline-none transition focus:border-zinc-950 focus:ring-2 focus:ring-zinc-200"
              placeholder="Paste the full posting, benefits, application instructions, compensation claims, and recruiter contact details."
            />
          </label>
          {error && (
            <div className="mt-4 flex items-start gap-2 rounded-md border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-800">
              <AlertTriangle size={17} className="mt-0.5 shrink-0" />
              <span>{error}</span>
            </div>
          )}
          <button
            type="submit"
            disabled={!canSubmit}
            className="mt-5 inline-flex h-11 items-center justify-center gap-2 rounded-md bg-zinc-950 px-5 text-sm font-semibold text-white transition hover:bg-zinc-800 disabled:cursor-not-allowed disabled:bg-zinc-300"
          >
            {isLoading ? <Loader2 size={18} className="animate-spin" /> : <Shield size={18} />}
            Analyze posting
          </button>
        </form>

        <aside className="rounded-lg border border-zinc-200 bg-white p-5 shadow-sm">
          {analysis ? <AnalysisPanel analysis={analysis} /> : <EmptyPanel />}
        </aside>
      </section>
    </main>
  );
}

function Field({
  label,
  value,
  onChange,
  required = false,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  required?: boolean;
}) {
  return (
    <label className="block">
      <span className="text-sm font-medium text-zinc-800">
        {label}
        {required ? " *" : ""}
      </span>
      <input
        value={value}
        onChange={(event) => onChange(event.target.value)}
        className="mt-2 h-11 w-full rounded-md border border-zinc-300 bg-white px-3 text-sm outline-none transition focus:border-zinc-950 focus:ring-2 focus:ring-zinc-200"
      />
    </label>
  );
}

function Metric({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <div className="flex items-center gap-2 rounded-md border border-zinc-200 bg-zinc-50 px-3 py-2">
      <span className="text-zinc-700">{icon}</span>
      <span className="font-medium text-zinc-700">{label}</span>
    </div>
  );
}

function EmptyPanel() {
  return (
    <div className="flex min-h-[420px] flex-col justify-center gap-4 text-center">
      <div className="mx-auto grid h-14 w-14 place-items-center rounded-md bg-zinc-100 text-zinc-600">
        <Shield size={28} />
      </div>
      <div>
        <h2 className="text-xl font-semibold text-zinc-950">Analysis will appear here</h2>
        <p className="mt-2 text-sm leading-6 text-zinc-600">
          Submit a posting to receive an authenticity score, risk tier, triggered flags, and model confidence.
        </p>
      </div>
    </div>
  );
}

function AnalysisPanel({ analysis }: { analysis: JobAnalysis }) {
  return (
    <div className="space-y-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-zinc-500">Authenticity score</p>
          <p className="mt-1 text-5xl font-semibold text-zinc-950">{analysis.score}</p>
        </div>
        <div className={`rounded-md border px-3 py-2 text-sm font-semibold ${riskStyles[analysis.risk]}`}>
          {analysis.risk} RISK
        </div>
      </div>
      <div className="h-3 overflow-hidden rounded-full bg-zinc-100">
        <div className="h-full rounded-full bg-zinc-950" style={{ width: `${analysis.score}%` }} />
      </div>
      <div className="grid grid-cols-2 gap-3">
        <Stat label="ML fraud confidence" value={`${analysis.ml_confidence.toFixed(1)}%`} />
        <Stat label="Rule penalty" value={`${analysis.heuristic_penalty}`} />
      </div>
      <div>
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">Explanation</h2>
        <p className="mt-2 text-sm leading-6 text-zinc-700">{analysis.explanation}</p>
      </div>
      <div>
        <h2 className="text-sm font-semibold uppercase tracking-wide text-zinc-500">Triggered flags</h2>
        <div className="mt-3 space-y-2">
          {analysis.flags.length > 0 ? (
            analysis.flags.map((flag) => (
              <div key={flag} className="flex items-center gap-2 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-900">
                <AlertTriangle size={16} className="shrink-0" />
                <span>{flag}</span>
              </div>
            ))
          ) : (
            <div className="flex items-center gap-2 rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-900">
              <CheckCircle2 size={16} className="shrink-0" />
              <span>No deterministic risk flags were triggered.</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-zinc-200 bg-zinc-50 p-3">
      <p className="text-xs font-medium uppercase tracking-wide text-zinc-500">{label}</p>
      <p className="mt-1 text-xl font-semibold text-zinc-950">{value}</p>
    </div>
  );
}
