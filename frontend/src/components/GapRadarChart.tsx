import type { SkillGapItem } from "@/lib/types";

export function GapRadarChart({ items }: { items: SkillGapItem[] }) {
  if (items.length === 0) return null;

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-base font-bold text-slate-900">
          Competency Profile vs. Role Benchmark
        </h3>
        <div className="flex items-center gap-4 text-xs text-slate-600">
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-teal-500" /> Current Level
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm bg-slate-300" /> Required Target
          </span>
        </div>
      </div>

      <div className="space-y-3">
        {items.map((item) => {
          const reqPct = (item.required_level / 5) * 100;
          const curPct = (item.current_level / 5) * 100;
          const barColor =
            item.gap === 0
              ? "bg-teal-500"
              : item.blocked_by_prerequisites.length > 0
              ? "bg-rose-500"
              : "bg-amber-500";

          return (
            <div key={item.skill_id} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-slate-800">
                  {item.skill_name}
                  {item.is_mandatory && (
                    <span className="ml-1.5 text-[10px] font-bold uppercase text-indigo-700">
                      Mandatory
                    </span>
                  )}
                </span>
                <span className="font-mono text-slate-600">
                  {item.current_level}/{item.required_level}
                  {item.verified_level !== null && (
                    <span className="ml-1.5 text-teal-700">
                      (Verified L{item.verified_level})
                    </span>
                  )}
                </span>
              </div>

              <div className="relative h-3 rounded-full bg-slate-100 overflow-hidden">
                <div
                  className="absolute inset-y-0 left-0 bg-slate-300/70 rounded-full"
                  style={{ width: `${reqPct}%` }}
                />
                <div
                  className={`relative h-full rounded-full transition-all ${barColor}`}
                  style={{ width: `${curPct}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
