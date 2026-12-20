"use client";

import Link from "next/link";
import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { GapRadarChart } from "@/components/GapRadarChart";
import { StatusBadge } from "@/components/StatusBadge";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { GapAnalysis, RoleProfile, User } from "@/lib/types";

function GapAnalysisContent() {
  const searchParams = useSearchParams();
  const { user, token } = useAuth();
  const [roles, setRoles] = useState<RoleProfile[]>([]);
  const [learners, setLearners] = useState<User[]>([]);
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [selectedLearnerId, setSelectedLearnerId] = useState("");
  const [analysis, setAnalysis] = useState<GapAnalysis | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    apiFetch<RoleProfile[]>("/roles").then((list) => {
      setRoles(list);
      const fromUrl = searchParams.get("roleId");
      if (fromUrl && list.some((r) => r.id === fromUrl)) {
        setSelectedRoleId(fromUrl);
      } else if (list[0]) {
        setSelectedRoleId(list[0].id);
      }
    });
  }, [searchParams]);

  useEffect(() => {
    if (!token || !user) return;
    if (user.role === "assessor" || user.role === "admin") {
      apiFetch<User[]>("/auth/learners", {}, token).then((list) => {
        setLearners(list);
        if (list[0]) setSelectedLearnerId((prev) => prev || list[0].id);
      });
    }
  }, [token, user]);

  useEffect(() => {
    if (!token || !selectedRoleId) return;
    setLoading(true);
    const qs = selectedLearnerId ? `?learner_id=${selectedLearnerId}` : "";
    apiFetch<GapAnalysis>(`/analytics/gap-analysis/${selectedRoleId}${qs}`, {}, token)
      .then(setAnalysis)
      .finally(() => setLoading(false));
  }, [token, selectedRoleId, selectedLearnerId]);

  if (!user || !token) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
        <h1 className="text-xl font-bold text-slate-900">Competency Gap Analysis</h1>
        <p className="text-sm text-slate-600">Sign in to evaluate Pandas &amp; scikit-learn role readiness.</p>
        <Link href="/login" className="inline-block px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">
          Sign in
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Gap Analysis &amp; Role Readiness</h1>
          <p className="text-sm text-slate-600">
            Weighted Pandas gap matrix, prerequisite blocker detection, and scikit-learn TF-IDF semantic fit.
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          {learners.length > 0 && (
            <select
              aria-label="Select learner"
              value={selectedLearnerId}
              onChange={(e) => setSelectedLearnerId(e.target.value)}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              {learners.map((l) => (
                <option key={l.id} value={l.id}>{l.full_name}</option>
              ))}
            </select>
          )}
          <select
            aria-label="Select target role"
            value={selectedRoleId}
            onChange={(e) => setSelectedRoleId(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            {roles.map((r) => (
              <option key={r.id} value={r.id}>{r.title}</option>
            ))}
          </select>
        </div>
      </div>

      {loading || !analysis ? (
        <div className="p-8 text-sm text-slate-500">Computing readiness scores...</div>
      ) : (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-xl border border-slate-200 p-5">
              <p className="text-xs font-semibold uppercase text-slate-500">Overall Readiness</p>
              <p className="text-3xl font-bold text-teal-700 mt-1">{analysis.readiness_score}%</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5">
              <p className="text-xs font-semibold uppercase text-slate-500">Assessor Verified</p>
              <p className="text-3xl font-bold text-indigo-700 mt-1">{analysis.verified_readiness_score}%</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5">
              <p className="text-xs font-semibold uppercase text-slate-500">Semantic Alignment</p>
              <p className="text-3xl font-bold text-slate-900 mt-1">{analysis.semantic_alignment_score}%</p>
            </div>
            <div className="bg-white rounded-xl border border-slate-200 p-5">
              <p className="text-xs font-semibold uppercase text-slate-500">Mandatory Gates</p>
              <p className="text-3xl font-bold text-slate-900 mt-1">
                {analysis.mandatory_met}/{analysis.mandatory_total}
              </p>
            </div>
          </div>

          <p className="text-sm bg-slate-900 text-slate-100 rounded-xl px-4 py-3">{analysis.summary}</p>

          <GapRadarChart items={analysis.items} />

          <div className="bg-white rounded-xl border border-slate-200 overflow-x-auto shadow-xs">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-4 py-3">Competency</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Current / Req</th>
                  <th className="px-4 py-3">Priority</th>
                  <th className="px-4 py-3">Prerequisite Blockers</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {analysis.items.map((item) => (
                  <tr key={item.skill_id}>
                    <td className="px-4 py-3 font-semibold text-slate-900">{item.skill_name}</td>
                    <td className="px-4 py-3"><StatusBadge variant={item.status} /></td>
                    <td className="px-4 py-3 font-mono text-xs">
                      L{item.current_level} / L{item.required_level}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs">{item.priority_score}</td>
                    <td className="px-4 py-3 text-xs text-rose-700">
                      {item.blocked_by_prerequisites.length > 0
                        ? item.blocked_by_prerequisites.join(", ")
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

export default function GapAnalysisPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading gap analysis...</div>}>
      <GapAnalysisContent />
    </Suspense>
  );
}
