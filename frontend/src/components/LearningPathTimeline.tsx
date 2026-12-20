import { CheckCircle2, Circle, Clock } from "lucide-react";
import type { LearningPathStep } from "@/lib/types";

interface LearningPathTimelineProps {
  steps: LearningPathStep[];
  completedSkillIds?: string[];
  onToggleComplete?: (skillId: string) => void;
}

export function LearningPathTimeline({
  steps,
  completedSkillIds = [],
  onToggleComplete,
}: LearningPathTimelineProps) {
  if (steps.length === 0) {
    return (
      <div className="bg-teal-50 border border-teal-200 rounded-xl p-6 text-sm text-teal-900">
        All target role competencies and prerequisites are already met!
      </div>
    );
  }

  return (
    <ol className="space-y-4">
      {steps.map((step) => {
        const isDone = completedSkillIds.includes(step.skill_id);
        return (
          <li
            key={step.skill_id}
            className={`bg-white rounded-xl border p-5 shadow-xs transition-colors ${
              isDone ? "border-teal-300 bg-teal-50/30" : "border-slate-200"
            }`}
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="flex items-start gap-3">
                {onToggleComplete ? (
                  <button
                    type="button"
                    onClick={() => onToggleComplete(step.skill_id)}
                    aria-label={`Mark ${step.skill_name} as ${
                      isDone ? "incomplete" : "complete"
                    }`}
                    className="mt-0.5 text-teal-600 hover:text-teal-500"
                  >
                    {isDone ? (
                      <CheckCircle2 className="w-5 h-5" />
                    ) : (
                      <Circle className="w-5 h-5 text-slate-400" />
                    )}
                  </button>
                ) : (
                  <span className="mt-0.5 inline-flex items-center justify-center w-6 h-6 rounded-full bg-slate-900 text-white text-xs font-bold">
                    {step.order}
                  </span>
                )}
                <div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="text-[11px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-indigo-50 text-indigo-700">
                      Phase {step.phase}
                    </span>
                    <span className="text-xs text-slate-500">{step.category}</span>
                  </div>
                  <h3 className="text-base font-bold text-slate-900 mt-1">
                    {step.skill_name}
                  </h3>
                  <p className="text-sm text-slate-600 mt-1">{step.rationale}</p>
                </div>
              </div>

              <div className="text-right space-y-1">
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700">
                  <Clock className="w-3.5 h-3.5" aria-hidden="true" />
                  {step.estimated_hours}h
                </span>
                <p className="text-xs font-mono text-slate-500">
                  L{step.current_level} → Target L{step.target_level}
                </p>
              </div>
            </div>

            {(step.prerequisites.length > 0 || step.unlocks.length > 0) && (
              <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap gap-4 text-xs text-slate-600">
                {step.prerequisites.length > 0 && (
                  <span>
                    <strong className="text-slate-800">Prerequisites:</strong>{" "}
                    {step.prerequisites.join(", ")}
                  </span>
                )}
                {step.unlocks.length > 0 && (
                  <span>
                    <strong className="text-teal-700">Unlocks:</strong>{" "}
                    {step.unlocks.join(", ")}
                  </span>
                )}
              </div>
            )}
          </li>
        );
      })}
    </ol>
  );
}
