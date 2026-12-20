"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ArrowRight, Award, BarChart3, Briefcase, GitFork, Layers } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { GraphSnapshot, RoleFitSummary, RoleProfile, Skill } from "@/lib/types";

export default function OverviewPage() {
  const { user, token } = useAuth();
  const [skills, setSkills] = useState<Skill[]>([]);
  const [roles, setRoles] = useState<RoleProfile[]>([]);
  const [graph, setGraph] = useState<GraphSnapshot | null>(null);
  const [fits, setFits] = useState<RoleFitSummary[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      apiFetch<Skill[]>("/skills"),
      apiFetch<RoleProfile[]>("/roles"),
      apiFetch<GraphSnapshot>("/graph", {}, token),
    ])
      .then(([s, r, g]) => {
        setSkills(s);
        setRoles(r);
        setGraph(g);
      })
      .catch((err) => setError(err.message));
  }, [token]);

  useEffect(() => {
    if (!token) {
      setFits([]);
      return;
    }
    apiFetch<RoleFitSummary[]>("/analytics/role-fit", {}, token)
      .then(setFits)
      .catch(() => setFits([]));
  }, [token]);

  return (
    <div className="space-y-8">
      <section className="bg-slate-950 text-white rounded-2xl p-6 sm:p-8 shadow-sm border border-slate-800">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <span className="inline-block px-2.5 py-1 rounded-full text-xs font-semibold bg-teal-500/20 text-teal-300 border border-teal-500/30">
              Competency Intelligence Platform
            </span>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">
              {user ? `Welcome back, ${user.full_name}` : "SkillGraph Competency Intelligence"}
            </h1>
            <p className="text-sm sm:text-base text-slate-300 leading-relaxed">
              Explore prerequisite DAG dependencies in Neo4j, submit evidence for assessor sign-off,
              and run Pandas &amp; scikit-learn readiness diagnostics against employer role profiles.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link
              href={user ? "/gap-analysis" : "/login"}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-teal-500 hover:bg-teal-400 text-slate-950 font-semibold text-sm transition-colors"
            >
              {user ? "Open Gap Analysis" : "Sign in to Demo"}
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              href="/graph"
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white font-semibold text-sm transition-colors"
            >
              Explore DAG
            </Link>
          </div>
        </div>
      </section>

      {error && (
        <div role="alert" className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-sm text-rose-800">
          API connection error: {error}
        </div>
      )}

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase">
            <span>Taxonomy Skills</span>
            <Layers className="w-4 h-4 text-teal-600" />
          </div>
          <p className="text-3xl font-bold text-slate-900 mt-2">{skills.length}</p>
          <p className="text-xs text-slate-500 mt-1">Structured rubric competencies</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase">
            <span>Prerequisite Edges</span>
            <GitFork className="w-4 h-4 text-indigo-600" />
          </div>
          <p className="text-3xl font-bold text-slate-900 mt-2">{graph?.edges.length ?? 0}</p>
          <p className="text-xs text-slate-500 mt-1">Cycle-checked Neo4j DAG links</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase">
            <span>Role Profiles</span>
            <Briefcase className="w-4 h-4 text-amber-600" />
          </div>
          <p className="text-3xl font-bold text-slate-900 mt-2">{roles.length}</p>
          <p className="text-xs text-slate-500 mt-1">Weighted employer benchmarks</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase">
            <span>Top Role Readiness</span>
            <BarChart3 className="w-4 h-4 text-teal-600" />
          </div>
          <p className="text-3xl font-bold text-slate-900 mt-2">
            {fits.length > 0 ? `${fits[0].readiness_score}%` : "—"}
          </p>
          <p className="text-xs text-slate-500 mt-1 truncate">
            {fits.length > 0 ? fits[0].role_title : "Sign in to score readiness"}
          </p>
        </div>
      </section>

      {fits.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-lg font-bold text-slate-900">Your Role-Fit Snapshot</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {fits.map((fit) => (
              <Link
                key={fit.role_id}
                href={`/gap-analysis?roleId=${fit.role_id}`}
                className="bg-white rounded-xl border border-slate-200 p-5 hover:border-teal-400 transition-colors space-y-2"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold uppercase text-indigo-700">
                    {fit.seniority} · {fit.department}
                  </span>
                  <span className="text-lg font-bold text-teal-700">{fit.readiness_score}%</span>
                </div>
                <h3 className="font-bold text-slate-900">{fit.role_title}</h3>
                <p className="text-xs text-slate-500">
                  Verified: {fit.verified_readiness_score}% · Semantic Fit: {fit.semantic_alignment_score}%
                </p>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Link href="/taxonomy" className="bg-white rounded-xl border border-slate-200 p-5 hover:border-teal-400 transition-colors space-y-1.5">
          <Layers className="w-5 h-5 text-teal-600" />
          <h3 className="font-bold text-slate-900">Skill Taxonomy</h3>
          <p className="text-sm text-slate-600">Browse domains, difficulty tiers, and assessment rubrics.</p>
        </Link>
        <Link href="/evidence" className="bg-white rounded-xl border border-slate-200 p-5 hover:border-teal-400 transition-colors space-y-1.5">
          <Award className="w-5 h-5 text-amber-600" />
          <h3 className="font-bold text-slate-900">Self &amp; Assessor Evidence</h3>
          <p className="text-sm text-slate-600">Submit project artifacts or verify learner competency claims.</p>
        </Link>
        <Link href="/learning-paths" className="bg-white rounded-xl border border-slate-200 p-5 hover:border-teal-400 transition-colors space-y-1.5">
          <GitFork className="w-5 h-5 text-indigo-600" />
          <h3 className="font-bold text-slate-900">Topological Learning Paths</h3>
          <p className="text-sm text-slate-600">Generate ordered study roadmaps honoring prerequisite chains.</p>
        </Link>
      </section>
    </div>
  );
}
