"use client";

import { useState, type FormEvent } from "react";
import { apiFetch, ApiError } from "@/lib/api";
import type { EvidenceItem, Skill } from "@/lib/types";

interface EvidenceFormProps {
  skills: Skill[];
  token: string;
  onSubmitted: (item: EvidenceItem) => void;
}

export function EvidenceForm({ skills, token, onSubmitted }: EvidenceFormProps) {
  const [skillId, setSkillId] = useState(skills[0]?.id ?? "");
  const [selfLevel, setSelfLevel] = useState(3);
  const [hours, setHours] = useState(25);
  const [artifactUrl, setArtifactUrl] = useState("");
  const [summary, setSummary] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const created = await apiFetch<EvidenceItem>(
        "/evidence",
        {
          method: "POST",
          body: JSON.stringify({
            skill_id: skillId || skills[0]?.id,
            self_level: Number(selfLevel),
            hours_practiced: Number(hours),
            artifact_url: artifactUrl.trim() || null,
            summary: summary.trim(),
          }),
        },
        token
      );
      setSummary("");
      setArtifactUrl("");
      onSubmitted(created);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to submit evidence.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4"
    >
      <h2 className="text-base font-bold text-slate-900">Submit Competency Evidence</h2>

      {error && (
        <div role="alert" className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-800">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <label className="block text-sm font-medium text-slate-700">
          Skill
          <select
            value={skillId || skills[0]?.id || ""}
            onChange={(e) => setSkillId(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
          >
            {skills.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name} (L{s.difficulty_level})
              </option>
            ))}
          </select>
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Self-Assessed Level (1-5)
          <input
            type="number"
            min={1}
            max={5}
            value={selfLevel}
            onChange={(e) => setSelfLevel(Number(e.target.value))}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Hours Practiced
          <input
            type="number"
            min={0}
            max={5000}
            value={hours}
            onChange={(e) => setHours(Number(e.target.value))}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </label>
      </div>

      <label className="block text-sm font-medium text-slate-700">
        Artifact / Repository URL (optional)
        <input
          type="url"
          value={artifactUrl}
          onChange={(e) => setArtifactUrl(e.target.value)}
          placeholder="https://github.com/org/project"
          className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
      </label>

      <label className="block text-sm font-medium text-slate-700">
        Evidence Summary & Outcomes
        <textarea
          required
          minLength={15}
          rows={3}
          value={summary}
          onChange={(e) => setSummary(e.target.value)}
          placeholder="Describe concrete projects, production benchmarks, or assessment deliverables..."
          className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
        />
      </label>

      <button
        type="submit"
        disabled={submitting || skills.length === 0}
        className="px-4 py-2 rounded-lg text-sm font-semibold bg-teal-600 text-white hover:bg-teal-500 disabled:opacity-60"
      >
        {submitting ? "Submitting..." : "Submit for Assessor Verification"}
      </button>
    </form>
  );
}
