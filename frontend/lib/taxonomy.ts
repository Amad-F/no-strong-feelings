import data from "./taxonomy.json";

export const ROLES = data.roles as Record<string, string[]>;
export const LEVELS = data.levels as string[];
export const COMPANY_TYPES = data.companyTypes as { value: string; hint: string }[];
export const WORK_MODES = data.workModes as string[];
export const HOURS = data.hours as { value: string; label: string; hint: string }[];
export const BUDGETS = data.budgets as string[];
export const LEARNING_STYLES = data.learningStyles as { value: string; hint: string }[];
export const LOCATIONS = data.locations as Record<string, string[]>;

export type Prefs = {
  target_track: string; target_level: string; company_tier: string; country: string; city: string;
  work_mode: string; hours_per_week: string; budget: string; learning_style: string;
};
export type Keyword = { keyword: string; frequency_pct: number; category: string; on_cv: boolean };
export type Milestone = { type: string; title: string; provider?: string | null; cost?: string | null; url?: string | null; deliverable?: string | null; skills_gained: string[] };
export type Phase = {
  phase_number: number; timeframe: string; theme: string; milestones: Milestone[];
  cv_injection_guide: { unlock_at: string; target_section: string; keywords_to_add: string[]; actionable_advice: string };
};
export type Roadmap = {
  summary: {
    current_profile: string; target_profile: string; roadmap_duration: string; rationale: string;
    top_market_keywords: Keyword[]; estimated_cost: string; skills_matched: number;
    jobs_analyzed: { global: number; local: number };
    data_sources: Record<string, string>;
  };
  phases: Phase[];
};
export type StepState = { status: "idle" | "running" | "done"; message: string };
