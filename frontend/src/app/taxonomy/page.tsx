"use client";

import { useEffect, useMemo, useState } from "react";
import { Plus, Search } from "lucide-react";
import { SkillCard } from "@/components/SkillCard";
import { SkillModal } from "@/components/SkillModal";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { Skill } from "@/lib/types";

export default function TaxonomyPage() {
  const { user, token } = useAuth();
  const [skills, setSkills] = useState<Skill[]>([]);
  const [search, setSearch] = useState("");
  const [domainFilter, setDomainFilter] = useState("ALL");
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiFetch<Skill[]>("/skills")
      .then(setSkills)
      .finally(() => setLoading(false));
  }, []);

  const domains = useMemo(
    () => ["ALL", ...Array.from(new Set(skills.map((s) => s.domain)))],
    [skills]
  );

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return skills.filter((s) => {
      if (domainFilter !== "ALL" && s.domain !== domainFilter) return false;
      if (!q) return true;
      return (
        s.name.toLowerCase().includes(q) ||
        s.description.toLowerCase().includes(q) ||
        s.tags.some((t) => t.toLowerCase().includes(q))
      );
    });
  }, [skills, search, domainFilter]);

  const canCreate = user && (user.role === "admin" || user.role === "assessor");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Skill Taxonomy</h1>
          <p className="text-sm text-slate-600">
            Canonical competencies, difficulty levels, and assessor verification rubrics.
          </p>
        </div>
        {canCreate && (
          <button
            type="button"
            onClick={() => setShowModal(true)}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-sm font-semibold"
          >
            <Plus className="w-4 h-4" />
            Add Skill
          </button>
        )}
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <label className="relative flex-1">
          <span className="sr-only">Search skills</span>
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter by skill name, description, or tag..."
            className="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 bg-white text-sm"
          />
        </label>
        <select
          aria-label="Filter by domain"
          value={domainFilter}
          onChange={(e) => setDomainFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          {domains.map((dom) => (
            <option key={dom} value={dom}>
              {dom === "ALL" ? "All Domains" : dom}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-slate-500">Loading skill taxonomy...</div>
      ) : filtered.length === 0 ? (
        <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No skills match the active filter.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((skill) => (
            <SkillCard key={skill.id} skill={skill} />
          ))}
        </div>
      )}

      {showModal && token && (
        <SkillModal
          token={token}
          onClose={() => setShowModal(false)}
          onCreated={(created) => {
            setSkills((prev) => [...prev, created]);
            setShowModal(false);
          }}
        />
      )}
    </div>
  );
}
