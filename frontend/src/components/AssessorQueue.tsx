"use client";

import { useState } from "react";
import { apiFetch, ApiError } from "@/lib/api";
import type { EvidenceItem } from "@/lib/types";
import { StatusBadge } from "./StatusBadge";

interface AssessorQueueProps {
  items: EvidenceItem[];
  token: string;
  onReviewed: (updated: EvidenceItem) => void;
}

export function AssessorQueue({ items, token, onReviewed }: AssessorQueueProps) {
  const [notesById, setNotesById] = useState<Record<string, string>>({});
  const [levelById, setLevelById] = useState<Record<string, number>>({});
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  async function submitDecision(
    item: EvidenceItem,
    status: "verified" | "needs_revision"
  ) {
    setError(null);
    setBusyId(item.id);
    const notes =
      notesById[item.id]?.trim() ||
      (status === "verified"
        ? "Verified evidence against competency rubric."
        : "Please attach reproducible test output or repository documentation.");
    const level = levelById[item.id] ?? item.self_level;
    try {
      const updated = await apiFetch<EvidenceItem>(
        `/evidence/${item.id}/review`,
        {
          method: "POST",
          body: JSON.stringify({
            status,
            verified_level: status === "verified" ? level : null,
            assessor_notes: notes,
          }),
        },
        token
      );
      onReviewed(updated);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Review failed.");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="space-y-4">
      {error && (
        <div role="alert" className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-800">
          {error}
        </div>
      )}
      {items.map((item) => (
        <article
          key={item.id}
          className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3"
        >
          <div className="flex flex-wrap items-start justify-between gap-2">
            <div>
              <h3 className="text-base font-bold text-slate-900">
                {item.skill_name} — {item.learner_name}
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Self-assessed Level {item.self_level} · {item.hours_practiced}h practiced
              </p>
            </div>
            <StatusBadge variant={item.status} />
          </div>

          <p className="text-sm text-slate-700">{item.summary}</p>
          {item.artifact_url && (
            <a
              href={item.artifact_url}
              target="_blank"
              rel="noreferrer"
              className="inline-block text-xs font-medium text-teal-700 hover:underline"
            >
              {item.artifact_url}
            </a>
          )}

          {item.status === "pending" && (
            <div className="pt-3 border-t border-slate-100 grid grid-cols-1 md:grid-cols-4 gap-3 items-end">
              <label className="block text-xs font-medium text-slate-700">
                Verified Level (1-5)
                <input
                  type="number"
                  min={1}
                  max={5}
                  value={levelById[item.id] ?? item.self_level}
                  onChange={(e) =>
                    setLevelById((prev) => ({
                      ...prev,
                      [item.id]: Number(e.target.value),
                    }))
                  }
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </label>

              <label className="md:col-span-2 block text-xs font-medium text-slate-700">
                Assessor Feedback
                <input
                  type="text"
                  value={notesById[item.id] ?? ""}
                  onChange={(e) =>
                    setNotesById((prev) => ({
                      ...prev,
                      [item.id]: e.target.value,
                    }))
                  }
                  placeholder="Rubric verification notes..."
                  className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </label>

              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => submitDecision(item, "verified")}
                  className="flex-1 px-3 py-2 rounded-lg text-xs font-semibold bg-teal-600 text-white hover:bg-teal-500 disabled:opacity-50"
                >
                  Verify
                </button>
                <button
                  type="button"
                  disabled={busyId === item.id}
                  onClick={() => submitDecision(item, "needs_revision")}
                  className="flex-1 px-3 py-2 rounded-lg text-xs font-semibold border border-rose-300 text-rose-700 hover:bg-rose-50 disabled:opacity-50"
                >
                  Revise
                </button>
              </div>
            </div>
          )}
        </article>
      ))}
    </div>
  );
}
