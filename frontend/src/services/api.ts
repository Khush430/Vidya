/**
 * The ONE module that talks to the Vidya backend (see API.md).
 *
 * The screens were generated against their own data shapes (types.ts). This file
 * translates the REAL backend responses into those shapes, so the screens stay
 * exactly as designed. If the backend changes, only this file needs updating.
 *
 * Mock mode: only when the server truly cannot be reached (a network failure).
 * A real error from the server (404, 500, ...) is shown as an error, never hidden
 * behind fake data. Mock data comes from docs/api_samples.json: real responses
 * captured from the real server, passed through the same translators.
 */
import samples from '../../../docs/api_samples.json';
import type {
  BadgeItem, CaseData, Chapter, CheckResult, GlossaryEntry, HintResult, PlayerState,
  ReviewItem, StatsAnalytics, SyllabusCase, Briefing,
} from '../types';

const S = samples as Record<string, any>;
const sample = (prefix: string) => {
  const key = Object.keys(S).find((k) => k.startsWith(prefix));
  return key ? JSON.parse(JSON.stringify(S[key])) : {};
};

// ------------------------------------------------------------------ plumbing

let isMockActive = false;
const listeners = new Set<(active: boolean) => void>();

export function subscribeMockStatus(cb: (active: boolean) => void) {
  listeners.add(cb);
  cb(isMockActive);
  return () => { listeners.delete(cb); };
}

function setMockMode(active: boolean) {
  if (isMockActive !== active) {
    isMockActive = active;
    listeners.forEach((cb) => cb(active));
  }
}

class ServerError extends Error {}

async function request(path: string, body?: unknown, mock?: () => any): Promise<any> {
  let res: Response;
  try {
    res = await fetch(path, {
      method: body === undefined ? 'GET' : 'POST',
      cache: 'no-store',
      headers: { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch (networkError) {
    // The server is not running (or this is a design preview): use the samples.
    if (!mock) throw networkError;
    setMockMode(true);
    return mock();
  }
  const data = await res.json().catch(() => ({ error: `HTTP ${res.status}` }));
  if (!res.ok) throw new ServerError(data.error || `Request failed (${res.status})`);
  setMockMode(false);
  return data;
}

// ---------------------------------------------------------------- translators

const KIND: Record<string, SyllabusCase['kind']> = { case: 'Normal', bughunt: 'Bug Hunt', boss: 'Boss Case' };
const RANKS = ['Rookie', 'Cadet', 'Analyst', 'Investigator', 'Detective', 'Senior Detective', 'Inspector', 'Chief Inspector'];
const GAPS = [1, 3, 7, 16, 35];

let lastState: any = null;          // raw /api/state, for statuses and "next case"
let lastSyllabus: any = null;       // raw /api/syllabus, for chapter titles and briefings

function toState(s: any): PlayerState {
  lastState = s;
  const top = s.next_rank == null;
  return {
    rank: { name: s.rank, badge_icon: 'Shield', level: Math.max(1, RANKS.indexOf(s.rank) + 1) },
    next_rank: s.next_rank ?? null,
    xp_into_rank: top ? 1 : s.xp_into_rank,
    xp_for_next: top ? 1 : s.xp_for_next,
    total_xp: s.xp,
    streak: s.streak,
    best_streak: s.best_streak,
    cases_solved: s.solved,
    total_cases: s.total,
    methods_mastered: s.methods_mastered,
    badges_count: s.badges,
    reviews_due: s.reviews_due,
    current_id: s.current_id ?? null,
    ...(() => {
      const cur = (s.cases || []).find((c: any) => c.id === s.current_id);
      return cur ? { current_title: `Case ${cur.n}: ${cur.title}`, current_concepts: cur.concepts } : {};
    })(),
  };
}

function statusOf(id: string): 'done' | 'current' | 'locked' {
  const c = lastState?.cases?.find((x: any) => x.id === id);
  return c?.status ?? 'locked';
}

function toChapters(syl: any): Chapter[] {
  lastSyllabus = syl;
  return (syl.chapters || []).map((ch: any) => ({
    id: ch.id,
    number: ch.n,
    title: ch.title,
    codename: ch.codename,
    phase: (syl.phases || []).find((p: any) => p.id === ch.phase)?.title ?? ch.phase,
    status: ch.status === 'built' ? 'available' : 'planned',
    solved_missions: ch.solved_missions,
    built_missions: ch.built_missions,
    topics: ch.topics,
    needs: ch.needs,
    cases: (ch.missions || []).map((m: any): SyllabusCase => ({
      id: m.id,
      number: m.n,
      title: m.title,
      kind: KIND[m.kind] ?? 'Normal',
      status: statusOf(m.id),
      methods_mastered: m.methods_mastered,
      methods_total: m.methods_total,
      concepts: m.concepts,
    })),
  }));
}

function toVariant(v: any) {
  return { id: v.id, label: v.label, hint: v.hint ?? '', bonus_xp: v.bonus ?? 10 };
}

function nextCaseAfter(id: string): string | null {
  const cases = lastState?.cases ?? [];
  const i = cases.findIndex((c: any) => c.id === id);
  return i >= 0 && i + 1 < cases.length ? cases[i + 1].id : null;
}

function briefingFor(chapterN: number): Briefing | undefined {
  const ch = lastSyllabus?.chapters?.find((c: any) => c.n === chapterN);
  return ch?.briefing ? { chapter: ch.n, title: ch.title, codename: ch.codename, ...ch.briefing } : undefined;
}

function toCase(c: any): CaseData {
  const chapter = lastSyllabus?.chapters?.find((ch: any) => ch.n === c.chapter);
  const variants = c.variants || [];
  return {
    id: c.id,
    number: c.n,
    title: c.title,
    chapter: c.chapter,
    chapter_title: chapter ? `Chapter ${c.chapter}: ${chapter.title}` : `Chapter ${c.chapter}`,
    kind: KIND[c.kind] ?? 'Normal',
    status: c.status,
    concepts: c.concepts,
    story: c.story,
    lesson: c.lesson,
    predict: c.predict
      ? {
          code: c.predict.code,
          prompt: "What does this print? Think, don't run it.",
          settled: c.predict.settled,
          tries_left: c.predict.tries_left,
          answer: c.predict.answer,
          explain: c.predict.explain,
          is_correct: c.predict.correct,
        }
      : undefined,
    files: c.files,
    readonly_files: c.readonly_files || {},
    methods_mastered: variants.filter((v: any) => v.mastered).length,
    methods_total: variants.length,
    hints_used: c.hints_used,
    hints_total: c.hints_total,
    next_case_id: nextCaseAfter(c.id),
    player_note: c.note || '',
    variants_remaining: variants.filter((v: any) => !v.mastered).map(toVariant),
    glossary: c.glossary || [],
    last_fail: c.last_fail ?? null,
    needs_missing: c.needs_missing || [],
    chapter_briefing_needed: !!c.chapter_briefing_needed,
    briefing: briefingFor(c.chapter),
  };
}

function toCheck(r: any): CheckResult {
  return {
    passed: r.passed,
    message: r.message,
    attempt_count: r.attempts,
    xp_solve: r.xp_solve,
    variants_earned: (r.variants_earned || []).map(toVariant),
    variants_remaining: (r.variants_remaining || []).map(toVariant),
    achievements: (r.achievements || []).map((b: any) => ({
      id: b.id, title: b.title, description: b.desc, icon: b.icon, xp: b.xp ?? 0,
    })),
    rank_up: r.rank_up ? { old_rank: r.rank_up.from, new_rank: r.rank_up.to } : null,
    next_case_id: r.next_case_id ?? null,
  };
}

const BADGE_ICON: Record<string, string> = {
  flame: 'Flame', brain: 'Brain', owl: 'Brain', crown: 'Award', star: 'Sparkles',
  bug: 'ShieldAlert', eye: 'Radio', crystal: 'Sparkles', masks: 'Sparkles', anvil: 'Cpu',
};
const BADGE_CATEGORY = (id: string): BadgeItem['category'] =>
  /^streak|night|early/.test(id) ? 'Speed'
    : /method|polymath|minds|scholar|oracle/.test(id) ? 'Mastery'
    : /clean|sharp|persistent|bug/.test(id) ? 'Perfection'
    : 'Progression';

// ------------------------------------------------------------------ endpoints

async function ensureSyllabus() {
  if (!lastSyllabus) await getSyllabus().catch(() => undefined);
}

export async function getState(): Promise<PlayerState> {
  return toState(await request('/api/state', undefined, () => sample('GET /api/state  (after')));
}

export async function getSyllabus(): Promise<Chapter[]> {
  if (!lastState) await getState().catch(() => undefined);
  return toChapters(await request('/api/syllabus', undefined, () => sample('GET /api/syllabus')));
}

export async function getCase(id: string): Promise<CaseData> {
  await ensureSyllabus();
  const raw = await request(`/api/case/${encodeURIComponent(id)}`, undefined, () =>
    id.startsWith('19') ? sample('GET /api/case/19') : sample('GET /api/case/current'));
  return toCase(raw);
}

export async function getStats(): Promise<StatsAnalytics> {
  await ensureSyllabus();
  const s = await request('/api/stats', undefined, () => sample('GET /api/stats'));
  const chapters = lastSyllabus?.chapters ?? [];
  return {
    predict_accuracy: s.predict_accuracy,
    predict_total: s.predict_rounds,
    avg_hints_per_case: s.avg_hints_per_case,
    methods_mastered: s.methods_mastered,
    methods_available: Math.max(1, s.methods_available),
    cases_by_difficulty: chapters.map((c: any) => ({ category: `Ch${c.n}`, count: c.solved_missions })),
    accuracy_over_time: chapters.map((c: any) => ({ week: `Ch${c.n}`, accuracy: c.percent })),
    concepts_learned: s.concepts_learned,
  };
}

export async function getBadges(): Promise<BadgeItem[]> {
  const r = await request('/api/badges', undefined, () => sample('GET /api/badges'));
  return (r.badges || []).map((b: any) => ({
    id: b.id,
    name: b.title,
    description: b.desc,
    icon: BADGE_ICON[b.icon] ?? 'Award',
    earned: b.earned,
    earned_date: b.earned_at ? String(b.earned_at).slice(0, 10) : null,
    xp_reward: b.xp,
    category: BADGE_CATEGORY(b.id),
  }));
}

export async function getReviews(): Promise<ReviewItem[]> {
  const r = await request('/api/reviews', undefined, () => sample('GET /api/reviews'));
  return (r.due || []).map((d: any) => ({
    key: d.key,
    case_id: d.mission_id,
    case_title: d.mission_title,
    question: d.question,
    interval_days: GAPS[Math.min(d.step ?? 0, GAPS.length - 1)],
  }));
}

export async function postPredict(id: string, answer: string) {
  return request('/api/predict', { id, answer }, () => sample('POST /api/predict  wrong'));
}

export async function postCheck(id: string, code: string, files?: Record<string, string>): Promise<CheckResult> {
  return toCheck(await request('/api/check', { id, code, files },
    () => sample('POST /api/check  solve, with')));
}

export async function postHint(id: string): Promise<HintResult> {
  const h = await request('/api/hint', { id }, () => sample('POST /api/hint  level 1'));
  return { hint_number: h.level, hints_total: h.total, text: h.text, is_solution: h.is_solution, xp_cost: h.xp_cost };
}

export async function postReviewReveal(key: string): Promise<{ answer: string }> {
  return request('/api/review/reveal', { key }, () => sample('POST /api/review/reveal'));
}

export async function postReviewAnswer(key: string, correct: boolean) {
  const r = await request('/api/review/answer', { key, correct }, () => sample('POST /api/review/answer'));
  return { next_interval_days: r.gap_days, reviews_remaining: 0, xp_gained: r.xp_gained ?? 0 };
}

export async function postNote(id: string, text: string): Promise<{ success: boolean }> {
  const r = await request('/api/note', { id, text }, () => sample('POST /api/note'));
  return { success: !!r.ok };
}

export async function postReset(): Promise<{ success: boolean; state: PlayerState }> {
  const r = await request('/api/reset', {}, () => ({ ok: true, state: sample('GET /api/state  (brand') }));
  return { success: !!r.ok, state: toState(r.state) };
}

// ----------------------------------------------- explanations (new features)

export async function explainWord(word: string): Promise<{ found: boolean; entry: GlossaryEntry | null; suggestions: string[] }> {
  return request('/api/explain', { word }, () => sample('POST /api/explain  found'));
}

export async function getGlossary(): Promise<GlossaryEntry[]> {
  const r = await request('/api/glossary', undefined, () => sample('GET /api/glossary'));
  return r.terms || [];
}

export async function postBriefed(chapter: number): Promise<void> {
  await request('/api/briefed', { chapter }, () => ({ ok: true }));
}
