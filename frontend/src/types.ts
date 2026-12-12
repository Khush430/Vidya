export interface RankInfo {
  name: string;
  badge_icon: string;
  level: number;
}

export interface PlayerState {
  rank: RankInfo;
  next_rank: string | null;
  xp_into_rank: number;
  xp_for_next: number;
  total_xp: number;
  streak: number;
  best_streak: number;
  cases_solved: number;
  total_cases: number;
  methods_mastered: number;
  badges_count: number;
  reviews_due: number;
  current_id: string | null;
  current_title?: string;
  current_concepts?: string[];
}

export interface SyllabusCase {
  id: string;
  number: number;
  title: string;
  kind?: 'Normal' | 'Bug Hunt' | 'Boss Case';
  status: 'done' | 'current' | 'locked';
  methods_mastered: number;
  methods_total: number;
  concepts: string[];
}

export interface Chapter {
  id: string;
  number: number;
  title: string;
  codename: string;
  phase: string;
  status: 'available' | 'planned';
  solved_missions: number;
  built_missions: number;
  cases: SyllabusCase[];
  topics?: string[];
  needs?: string[];
}

export interface PredictRound {
  code: string;
  prompt: string;
  settled: boolean;
  tries_left: number;
  answer?: string;
  explain?: string;
  user_guess?: string;
  is_correct?: boolean;
}

export interface VariantRemaining {
  id: string;
  label: string;
  hint: string;
  bonus_xp: number;
}

export interface VariantEarned {
  id: string;
  label: string;
  bonus_xp: number;
}

export interface AchievementBadge {
  id: string;
  title: string;
  description: string;
  icon: string;
  xp: number;
  date_earned?: string;
}

export interface CaseData {
  id: string;
  number: number;
  title: string;
  chapter_title: string;
  kind: 'Normal' | 'Bug Hunt' | 'Boss Case';
  status: 'done' | 'current' | 'locked';
  concepts: string[];
  story: string;
  lesson: string;
  predict?: PredictRound;
  files: Record<string, string>;
  readonly_files: Record<string, string>;
  methods_mastered: number;
  methods_total: number;
  hints_used: number;
  hints_total: number;
  next_case_id: string | null;
  player_note?: string;
  variants_remaining?: VariantRemaining[];
  // Added for the backend's explanation features
  chapter?: number;
  glossary?: { term: string; simple: string }[];
  last_fail?: string | null;
  needs_missing?: string[];
  chapter_briefing_needed?: boolean;
  briefing?: Briefing;
}

export interface CheckResult {
  passed: boolean;
  message: string;
  attempt_count: number;
  xp_solve?: number;
  variants_earned?: VariantEarned[];
  variants_remaining?: VariantRemaining[];
  achievements?: AchievementBadge[];
  rank_up?: {
    old_rank: string;
    new_rank: string;
  } | null;
  next_case_id?: string | null;
}

export interface HintResult {
  hint_number: number;
  hints_total: number;
  text: string;
  is_solution: boolean;
  xp_cost: number;
}

export interface ReviewItem {
  key: string;
  case_id: string;
  case_title: string;
  question: string;
  code_snippet?: string;
  answer?: string;
  revealed?: boolean;
  interval_days: number;
}

export interface StatsAnalytics {
  predict_accuracy: number;
  predict_total: number;
  avg_hints_per_case: number;
  methods_mastered: number;
  methods_available: number;
  cases_by_difficulty: { category: string; count: number }[];
  accuracy_over_time: { week: string; accuracy: number }[];
  concepts_learned: string[];
}

export interface BadgeItem {
  id: string;
  name: string;
  description: string;
  icon: string;
  earned: boolean;
  earned_date: string | null;
  xp_reward: number;
  category: 'Progression' | 'Mastery' | 'Perfection' | 'Speed';
}

export interface Briefing {
  chapter: number;
  title: string;
  codename: string;
  plain: string;
  picture?: string;
  why?: string;
  after?: string;
  words: string[];
}

export interface GlossaryEntry {
  key: string;
  term: string;
  chapter: number;
  simple: string;
  picture?: string;
  example?: string;
  trap?: string;
  related?: string[];
}
