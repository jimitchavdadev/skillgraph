import "@testing-library/jest-dom";
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { SkillCard } from "@/components/SkillCard";
import { StatusBadge } from "@/components/StatusBadge";
import { GapRadarChart } from "@/components/GapRadarChart";
import { LearningPathTimeline } from "@/components/LearningPathTimeline";
import type { Skill, SkillGapItem, LearningPathStep } from "@/lib/types";

describe("SkillGraph UI components", () => {
  it("renders SkillCard with rubric criteria and tags", () => {
    const skill: Skill = {
      id: "s1",
      slug: "fastapi-apis",
      name: "Async APIs with FastAPI",
      category: "Backend",
      domain: "Backend & ML",
      difficulty_level: 3,
      estimated_hours: 24,
      description: "Production REST APIs with Pydantic validation.",
      tags: ["fastapi", "pydantic"],
      rubric_criteria: ["Pydantic v2", "DI graph"],
      created_at: "2026-12-20T00:00:00Z",
    };
    render(<SkillCard skill={skill} />);
    expect(screen.getByText("Async APIs with FastAPI")).toBeInTheDocument();
    expect(screen.getByText("Pydantic v2")).toBeInTheDocument();
    expect(screen.getByText("#fastapi")).toBeInTheDocument();
  });

  it("renders StatusBadge variants", () => {
    render(<StatusBadge variant="verified" />);
    expect(screen.getByText("Verified")).toBeInTheDocument();
  });

  it("renders GapRadarChart with mandatory indicator", () => {
    const items: SkillGapItem[] = [
      {
        skill_id: "s1",
        skill_slug: "mlops-serving",
        skill_name: "MLOps & Model Serving",
        category: "Machine Learning",
        required_level: 4,
        current_level: 1,
        verified_level: null,
        self_level: 1,
        gap: 3,
        weight: 1.5,
        is_mandatory: true,
        priority_score: 6.75,
        blocked_by_prerequisites: ["Kubernetes Orchestration"],
        status: "blocked",
      },
    ];
    render(<GapRadarChart items={items} />);
    expect(screen.getByText("MLOps & Model Serving")).toBeInTheDocument();
    expect(screen.getByText("Mandatory")).toBeInTheDocument();
  });

  it("invokes onToggleComplete in LearningPathTimeline", () => {
    const onToggle = vi.fn();
    const steps: LearningPathStep[] = [
      {
        order: 1,
        phase: 1,
        skill_id: "s1",
        skill_slug: "kubernetes-ops",
        skill_name: "Kubernetes Orchestration",
        category: "Infrastructure",
        difficulty_level: 4,
        estimated_hours: 20,
        current_level: 0,
        target_level: 3,
        prerequisites: ["Containerization & Docker"],
        unlocks: ["MLOps & Model Serving"],
        rationale: "Direct target for Senior ML Platform Engineer.",
      },
    ];
    render(
      <LearningPathTimeline
        steps={steps}
        completedSkillIds={[]}
        onToggleComplete={onToggle}
      />
    );
    const btn = screen.getByRole("button", {
      name: /Mark Kubernetes Orchestration as complete/i,
    });
    fireEvent.click(btn);
    expect(onToggle).toHaveBeenCalledWith("s1");
  });
});
