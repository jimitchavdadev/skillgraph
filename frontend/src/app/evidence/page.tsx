"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AssessorQueue } from "@/components/AssessorQueue";
import { EvidenceForm } from "@/components/EvidenceForm";
import { StatusBadge } from "@/components/StatusBadge";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { EvidenceItem, Skill } from "@/lib/types";

export default function EvidencePage() {
  const { user, token } = useAuth();
  const [skills, setSkills] = useState<Skill[]>([]);
  const [evidence, setEvidence] = useState<EvidenceItem[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<Skill[]>("/skills").then(setSkills);
  }, []);

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    const qs = statusFilter !== "ALL" ? `?status=${statusFilter}` : "";
    apiFetch<EvidenceItem[]>(`/evidence${qs}`, {}, token)
      .then(setEvidence)
      .finally(() => setLoading(false));
  }, [token, statusFilter]);

  if (!user || !token) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
        <h1 className="text-xl font-bold text-slate-900">Competency Evidence &amp; Assessor Review</h1>
        <p className="text-sm text-slate-600">Sign in as a Learner or Assessor to submit or verify evidence.</p>
        <Link href="/login" className="inline-block px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">
          Sign in
        </Link>
      </div>
    );
  }

  const isReviewer = user.role === "assessor" || user.role === "admin";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            {isReviewer ? "Assessor Verification Queue" : "My Competency Evidence"}
          </h1>
          <p className="text-sm text-slate-600">
            {isReviewer
              ? "Review learner submissions against rubric criteria and assign verified levels."
              : "Record self-assessed competencies and project artifacts for assessor verification."}
          </p>
        </div>
        <select
          aria-label="Filter evidence by status"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="ALL">All Statuses</option>
          <option value="pending">Pending Review</option>
          <option value="verified">Verified</option>
          <option value="needs_revision">Needs Revision</option>
        </select>
      </div>

      {user.role === "learner" && (
        <EvidenceForm
          skills={skills}
          token={token}
          onSubmitted={(item) => setEvidence((prev) => [item, ...prev])}
        />
      )}

      {loading ? (
        <div className="p-6 text-sm text-slate-500">Loading evidence submissions...</div>
      ) : evidence.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-6 text-sm text-slate-500">
          No evidence submissions match the selected status.
        </div>
      ) : isReviewer ? (
        <AssessorQueue
          items={evidence}
          token={token}
          onReviewed={(updated) =>
            setEvidence((prev) => prev.map((e) => (e.id === updated.id ? updated : e)))
          }
        />
      ) : (
        <div className="space-y-3">
          {evidence.map((item) => (
            <article key={item.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-base font-bold text-slate-900">{item.skill_name}</h2>
                <StatusBadge variant={item.status} />
              </div>
              <p className="text-sm text-slate-700">{item.summary}</p>
              <div className="flex flex-wrap gap-4 text-xs text-slate-500">
                <span>Self Level: L{item.self_level}</span>
                {item.verified_level !== null && (
                  <span className="font-semibold text-teal-700">
                    Assessor Verified: L{item.verified_level}
                  </span>
                )}
                <span>{item.hours_practiced}h practiced</span>
              </div>
              {item.assessor_notes && (
                <p className="text-xs bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-slate-700">
                  <strong>Assessor Notes:</strong> {item.assessor_notes}
                </p>
              )}
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
