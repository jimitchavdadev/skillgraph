export type UserRole = "learner" | "assessor" | "admin";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  title: string;
  is_active: boolean;
  created_at: string;
}

export interface Skill {
  id: string;
  slug: string;
  name: string;
  category: string;
  domain: string;
  difficulty_level: number;
  estimated_hours: number;
  description: string;
  tags: string[];
  rubric_criteria: string[];
  created_at: string;
}

export interface PrerequisiteEdge {
  source_skill_id: string;
  target_skill_id: string;
  required_level: number;
  rationale: string;
}

export interface GraphNode {
  id: string;
  slug: string;
  name: string;
  category: string;
  domain: string;
  difficulty_level: number;
  estimated_hours: number;
  depth: number;
  learner_level: number;
  verified: boolean;
}

export interface GraphSnapshot {
  nodes: GraphNode[];
  edges: PrerequisiteEdge[];
}

export interface EvidenceItem {
  id: string;
  learner_id: string;
  learner_name?: string | null;
  skill_id: string;
  skill_name?: string | null;
  skill_slug?: string | null;
  self_level: number;
  verified_level: number | null;
  status: "pending" | "verified" | "needs_revision";
  summary: string;
  artifact_url: string | null;
  hours_practiced: number;
  assessor_id: string | null;
  assessor_notes: string | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface RoleRequirement {
  id: string;
  skill_id: string;
  skill_name?: string | null;
  skill_slug?: string | null;
  required_level: number;
  weight: number;
  is_mandatory: boolean;
}

export interface RoleProfile {
  id: string;
  slug: string;
  title: string;
  department: string;
  seniority: string;
  description: string;
  created_at: string;
  requirements: RoleRequirement[];
}

export interface SkillGapItem {
  skill_id: string;
  skill_slug: string;
  skill_name: string;
  category: string;
  required_level: number;
  current_level: number;
  verified_level: number | null;
  self_level: number | null;
  gap: number;
  weight: number;
  is_mandatory: boolean;
  priority_score: number;
  blocked_by_prerequisites: string[];
  status: "mastered" | "met_self" | "blocked" | "gap";
}

export interface GapAnalysis {
  learner_id: string;
  learner_name: string;
  role_id: string;
  role_title: string;
  readiness_score: number;
  verified_readiness_score: number;
  semantic_alignment_score: number;
  mandatory_met: number;
  mandatory_total: number;
  summary: string;
  items: SkillGapItem[];
}

export interface RoleFitSummary {
  role_id: string;
  role_slug: string;
  role_title: string;
  department: string;
  seniority: string;
  readiness_score: number;
  verified_readiness_score: number;
  semantic_alignment_score: number;
  missing_mandatory_count: number;
}

export interface LearningPathStep {
  order: number;
  phase: number;
  skill_id: string;
  skill_slug: string;
  skill_name: string;
  category: string;
  difficulty_level: number;
  estimated_hours: number;
  current_level: number;
  target_level: number;
  prerequisites: string[];
  unlocks: string[];
  rationale: string;
}

export interface LearningPath {
  learner_id: string;
  role_id: string;
  role_title: string;
  total_steps: number;
  total_estimated_hours: number;
  steps: LearningPathStep[];
}

export interface SavedLearningPlan {
  id: string;
  learner_id: string;
  role_profile_id: string;
  title: string;
  steps: LearningPathStep[];
  completed_skill_ids: string[];
  created_at: string;
}
