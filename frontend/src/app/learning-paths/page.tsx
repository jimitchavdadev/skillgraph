"use client";

import Link from "next/link";
import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { BookmarkPlus } from "lucide-react";
import { LearningPathTimeline } from "@/components/LearningPathTimeline";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { LearningPath, RoleProfile, SavedLearningPlan } from "@/lib/types";

function LearningPathsContent() {
  const searchParams = useSearchParams();
  const { user, token } = useAuth();
  const [roles, setRoles] = useState<RoleProfile[]>([]);
  const [selectedRoleId, setSelectedRoleId] = useState("");
  const [pathData, setPathData] = useState<LearningPath | null>(null);
  const [savedPlans, setSavedPlans] = useState<SavedLearningPlan[]>([]);
  const [saving, setSaving] = useState(false);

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
    if (!token || !selectedRoleId) return;
    apiFetch<LearningPath>(`/analytics/learning-path/${selectedRoleId}`, {}, token).then(
      setPathData
    );
    apiFetch<SavedLearningPlan[]>("/analytics/learning-plans", {}, token).then(
      setSavedPlans
    );
  }, [token, selectedRoleId]);

  async function handleSavePlan() {
    if (!token || !selectedRoleId) return;
    setSaving(true);
    try {
      const saved = await apiFetch<SavedLearningPlan>(
        `/analytics/learning-plans/${selectedRoleId}`,
        { method: "POST" },
        token
      );
      setSavedPlans((prev) => [saved, ...prev]);
    } finally {
      setSaving(false);
    }
  }

  async function handleToggle(planId: string, skillId: string) {
    if (!token) return;
    const updated = await apiFetch<SavedLearningPlan>(
      `/analytics/learning-plans/${planId}/toggle/${skillId}`,
      { method: "POST" },
      token
    );
    setSavedPlans((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
  }

  if (!user || !token) {
    return (
      <div className="bg-white rounded-xl border border-slate-200 p-8 text-center space-y-3">
        <h1 className="text-xl font-bold text-slate-900">Topological Learning-Path Planner</h1>
        <p className="text-sm text-slate-600">Sign in to generate and track personalized prerequisite-aware roadmaps.</p>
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
          <h1 className="text-2xl font-bold text-slate-900">Learning-Path Suggestions</h1>
          <p className="text-sm text-slate-600">
            Topologically ordered study plan resolving foundational prerequisites before target role skills.
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          <select
            aria-label="Select target role for learning path"
            value={selectedRoleId}
            onChange={(e) => setSelectedRoleId(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            {roles.map((r) => (
              <option key={r.id} value={r.id}>{r.title}</option>
            ))}
          </select>

          <button
            type="button"
            disabled={saving || !selectedRoleId}
            onClick={handleSavePlan}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold disabled:opacity-60"
          >
            <BookmarkPlus className="w-4 h-4" />
            {saving ? "Saving..." : "Save Roadmap"}
          </button>
        </div>
      </div>

      {pathData && (
        <div className="space-y-4">
          <div className="flex flex-wrap gap-4 bg-white rounded-xl border border-slate-200 p-4 text-sm">
            <span><strong>Target Role:</strong> {pathData.role_title}</span>
            <span><strong>Steps:</strong> {pathData.total_steps}</span>
            <span><strong>Estimated Effort:</strong> {pathData.total_estimated_hours}h</span>
          </div>
          <LearningPathTimeline steps={pathData.steps} />
        </div>
      )}

      {savedPlans.length > 0 && (
        <section className="space-y-4 pt-4 border-t border-slate-200">
          <h2 className="text-lg font-bold text-slate-900">Saved Roadmaps &amp; Progress</h2>
          {savedPlans.map((plan) => (
            <div key={plan.id} className="space-y-3 bg-slate-100/80 rounded-2xl p-5 border border-slate-200">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-slate-900">{plan.title}</h3>
                <span className="text-xs font-semibold text-teal-700">
                  {plan.completed_skill_ids.length} / {plan.steps.length} completed
                </span>
              </div>
              <LearningPathTimeline
                steps={plan.steps}
                completedSkillIds={plan.completed_skill_ids}
                onToggleComplete={(skillId) => handleToggle(plan.id, skillId)}
              />
            </div>
          ))}
        </section>
      )}
    </div>
  );
}

export default function LearningPathsPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading learning paths...</div>}>
      <LearningPathsContent />
    </Suspense>
  );
}
