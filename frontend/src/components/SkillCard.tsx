import { Clock, Layers } from "lucide-react";
import type { Skill } from "@/lib/types";

export function SkillCard({ skill }: { skill: Skill }) {
  return (
    <article className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs hover:border-teal-400/60 transition-colors flex flex-col justify-between gap-4">
      <div className="space-y-2.5">
        <div className="flex items-start justify-between gap-2">
          <div>
            <span className="text-[11px] font-semibold uppercase tracking-wider text-teal-700">
              {skill.domain} · {skill.category}
            </span>
            <h3 className="text-base font-bold text-slate-900 mt-0.5">{skill.name}</h3>
          </div>
          <span className="shrink-0 px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-xs font-mono font-semibold">
            L{skill.difficulty_level}
          </span>
        </div>

        <p className="text-sm text-slate-600 leading-relaxed">{skill.description}</p>

        {skill.rubric_criteria.length > 0 && (
          <div className="pt-1">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
              Assessment Rubric
            </p>
            <ul className="text-xs text-slate-600 space-y-0.5 list-disc list-inside">
              {skill.rubric_criteria.slice(0, 3).map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2 flex-wrap">
        <div className="flex flex-wrap gap-1.5">
          {skill.tags.slice(0, 3).map((tag) => (
            <span
              key={tag}
              className="px-2 py-0.5 text-[11px] font-medium rounded bg-slate-100 text-slate-600"
            >
              #{tag}
            </span>
          ))}
        </div>
        <div className="flex items-center gap-3 text-xs text-slate-500 font-medium">
          <span className="inline-flex items-center gap-1">
            <Clock className="w-3.5 h-3.5" aria-hidden="true" />
            {skill.estimated_hours}h
          </span>
          <span className="inline-flex items-center gap-1 font-mono text-[11px]">
            <Layers className="w-3.5 h-3.5" aria-hidden="true" />
            {skill.slug}
          </span>
        </div>
      </div>
    </article>
  );
}
