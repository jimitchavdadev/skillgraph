"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { Briefcase, Plus } from "lucide-react";
import { apiFetch, ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { RoleProfile, Skill } from "@/lib/types";

export default function RolesPage() {
  const { user, token } = useAuth();
  const [roles, setRoles] = useState<RoleProfile[]>([]);
  const [skills, setSkills] = useState<Skill[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [slug, setSlug] = useState("");
  const [title, setTitle] = useState("");
  const [department, setDepartment] = useState("Engineering");
  const [seniority, setSeniority] = useState("Senior");
  const [description, setDescription] = useState("");
  const [selectedSkillId, setSelectedSkillId] = useState("");
  const [reqLevel, setReqLevel] = useState(3);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiFetch<RoleProfile[]>("/roles").then(setRoles);
    apiFetch<Skill[]>("/skills").then((list) => {
      setSkills(list);
      if (list[0]) setSelectedSkillId(list[0].id);
    });
  }, []);

  async function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!token) return;
    setError(null);
    try {
      const created = await apiFetch<RoleProfile>(
        "/roles",
        {
          method: "POST",
          body: JSON.stringify({
            slug: slug.trim().toLowerCase(),
            title: title.trim(),
            department: department.trim(),
            seniority: seniority.trim(),
            description: description.trim(),
            requirements: [
              {
                skill_id: selectedSkillId,
                required_level: Number(reqLevel),
                weight: 1.5,
                is_mandatory: true,
              },
            ],
          }),
        },
        token
      );
      setRoles((prev) => [...prev, created]);
      setShowCreate(false);
      setSlug("");
      setTitle("");
      setDescription("");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to create role profile.");
    }
  }

  const canCreate = user && (user.role === "admin" || user.role === "assessor");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Employer Role Profiles</h1>
          <p className="text-sm text-slate-600">
            Target competency benchmarks with weighted requirements and mandatory gates.
          </p>
        </div>
        {canCreate && (
          <button
            type="button"
            onClick={() => setShowCreate((v) => !v)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold"
          >
            <Plus className="w-4 h-4" />
            New Role Profile
          </button>
        )}
      </div>

      {showCreate && (
        <form onSubmit={handleCreate} className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-3">
          <h2 className="text-base font-bold text-slate-900">Create Employer Role Benchmark</h2>
          {error && (
            <div role="alert" className="p-3 rounded-lg bg-rose-50 border border-rose-200 text-sm text-rose-800">
              {error}
            </div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input required pattern="^[a-z0-9-]+$" value={slug} onChange={(e) => setSlug(e.target.value)} placeholder="role-slug" className="rounded-lg border border-slate-300 px-3 py-2 text-sm font-mono" />
            <input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Role Title" className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
            <input required value={department} onChange={(e) => setDepartment(e.target.value)} placeholder="Department" className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
            <input required value={seniority} onChange={(e) => setSeniority(e.target.value)} placeholder="Seniority" className="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          </div>
          <textarea
            required
            minLength={10}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Role mission and architectural responsibilities..."
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <select
              value={selectedSkillId}
              onChange={(e) => setSelectedSkillId(e.target.value)}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm bg-white"
            >
              {skills.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
            <input
              type="number"
              min={1}
              max={5}
              value={reqLevel}
              onChange={(e) => setReqLevel(Number(e.target.value))}
              className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <button type="submit" className="px-4 py-2 rounded-lg bg-teal-600 text-white text-sm font-semibold">
            Save Role Profile
          </button>
        </form>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        {roles.map((role) => (
          <article key={role.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                  {role.seniority} · {role.department}
                </span>
                <h2 className="text-lg font-bold text-slate-900 mt-0.5">{role.title}</h2>
              </div>
              <Briefcase className="w-5 h-5 text-slate-400 shrink-0" />
            </div>

            <p className="text-sm text-slate-600">{role.description}</p>

            <div className="space-y-2">
              <p className="text-xs font-bold uppercase text-slate-500">Required Competencies</p>
              <div className="flex flex-wrap gap-2">
                {role.requirements.map((req) => (
                  <span
                    key={req.id}
                    className={`px-2.5 py-1 rounded-lg text-xs font-medium border ${
                      req.is_mandatory
                        ? "bg-indigo-50 border-indigo-200 text-indigo-900"
                        : "bg-slate-50 border-slate-200 text-slate-700"
                    }`}
                  >
                    {req.skill_name} · L{req.required_level} ({req.weight}x)
                  </span>
                ))}
              </div>
            </div>

            <div className="pt-2 flex gap-3">
              <Link
                href={`/gap-analysis?roleId=${role.id}`}
                className="text-xs font-semibold text-teal-700 hover:underline"
              >
                Analyze Skill Gaps →
              </Link>
              <Link
                href={`/learning-paths?roleId=${role.id}`}
                className="text-xs font-semibold text-indigo-700 hover:underline"
              >
                Generate Learning Path →
              </Link>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
