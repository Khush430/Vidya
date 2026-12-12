import {
  PlayerState,
  Chapter,
  CaseData,
  CheckResult,
  HintResult,
  ReviewItem,
  StatsAnalytics,
  BadgeItem
} from '../types';
import {
  initialMockState,
  initialMockSyllabus,
  mockCases,
  mockReviews,
  mockBadges,
  mockStats
} from './mockData';

// Local mutable state for realistic interactive preview when offline / no backend
let localState: PlayerState = JSON.parse(JSON.stringify(initialMockState));
let localCases: Record<string, CaseData> = JSON.parse(JSON.stringify(mockCases));
let localReviews: ReviewItem[] = JSON.parse(JSON.stringify(mockReviews));
let localBadges: BadgeItem[] = JSON.parse(JSON.stringify(mockBadges));
let localSyllabus: Chapter[] = JSON.parse(JSON.stringify(initialMockSyllabus));

// Mock mode observer
let isMockActive = false;
const listeners = new Set<(active: boolean) => void>();

export function subscribeMockStatus(cb: (active: boolean) => void) {
  listeners.add(cb);
  cb(isMockActive);
  return () => {
    listeners.delete(cb);
  };
}

function setMockMode(active: boolean) {
  if (isMockActive !== active) {
    isMockActive = active;
    listeners.forEach((cb) => cb(active));
  }
}

/**
 * Standard fetch wrapper that falls back to mock logic if network fails.
 * Real backend requests are always made first with cache: 'no-store'.
 */
async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit,
  mockFallback?: () => T | Promise<T>
): Promise<T> {
  try {
    const res = await fetch(endpoint, {
      ...options,
      cache: 'no-store',
      headers: {
        'Content-Type': 'application/json',
        ...(options?.headers || {})
      }
    });

    if (!res.ok) {
      const errorJson = await res.json().catch(() => ({ error: `HTTP ${res.status}` }));
      throw new Error(errorJson.error || `Request failed with ${res.status}`);
    }

    setMockMode(false);
    return (await res.json()) as T;
  } catch (err: any) {
    // If it is an explicit server error response with JSON message, throw it
    if (err.message && !err.message.includes('Failed to fetch') && !err.message.includes('NetworkError') && !err.message.includes('fetch')) {
      // Backend returned error or user threw error
      if (mockFallback) {
        setMockMode(true);
        return await mockFallback();
      }
      throw err;
    }

    // Network error: Fall back to mock
    setMockMode(true);
    if (mockFallback) {
      // simulate realistic small network delay for smooth feel
      await new Promise((r) => setTimeout(r, 140));
      return await mockFallback();
    }
    throw err;
  }
}

// 1. GET /api/state
export async function getState(): Promise<PlayerState> {
  return apiRequest<PlayerState>('/api/state', { method: 'GET' }, () => {
    return { ...localState };
  });
}

// 2. GET /api/syllabus
export async function getSyllabus(): Promise<Chapter[]> {
  return apiRequest<Chapter[]>('/api/syllabus', { method: 'GET' }, () => {
    return JSON.parse(JSON.stringify(localSyllabus));
  });
}

// 3. GET /api/case/{id}
export async function getCase(id: string): Promise<CaseData> {
  const caseId = id === 'current' ? (localState.current_id || '03_the_missing_payload') : id;
  return apiRequest<CaseData>(`/api/case/${caseId}`, { method: 'GET' }, () => {
    const found = localCases[caseId] || localCases['03_the_missing_payload'];
    if (!found) {
      throw new Error(`Case ${caseId} not found in archives`);
    }
    return JSON.parse(JSON.stringify(found));
  });
}

// 4. GET /api/stats
export async function getStats(): Promise<StatsAnalytics> {
  return apiRequest<StatsAnalytics>('/api/stats', { method: 'GET' }, () => {
    return { ...mockStats, methods_mastered: localState.methods_mastered };
  });
}

// 5. GET /api/badges
export async function getBadges(): Promise<BadgeItem[]> {
  return apiRequest<BadgeItem[]>('/api/badges', { method: 'GET' }, () => {
    return JSON.parse(JSON.stringify(localBadges));
  });
}

// 6. GET /api/reviews
export async function getReviews(): Promise<ReviewItem[]> {
  return apiRequest<ReviewItem[]>('/api/reviews', { method: 'GET' }, () => {
    return JSON.parse(JSON.stringify(localReviews));
  });
}

// 7. POST /api/predict
export async function postPredict(
  id: string,
  answer: string
): Promise<{ correct: boolean; settled: boolean; tries_left: number; explain?: string; answer?: string }> {
  return apiRequest(
    '/api/predict',
    {
      method: 'POST',
      body: JSON.stringify({ id, answer })
    },
    () => {
      const theCase = localCases[id];
      if (!theCase || !theCase.predict) {
        throw new Error('No prediction puzzle on this case.');
      }
      const p = theCase.predict;
      const normalizedGuess = answer.trim().replace(/"/g, "'");
      const normalizedAns = p.answer ? p.answer.trim().replace(/"/g, "'") : '';
      const isMatch = normalizedGuess === normalizedAns;

      p.user_guess = answer;
      p.tries_left = Math.max(0, p.tries_left - 1);

      if (isMatch) {
        p.settled = true;
        p.is_correct = true;
        localState.total_xp += 50;
        localState.xp_into_rank += 50;
        return {
          correct: true,
          settled: true,
          tries_left: p.tries_left,
          answer: p.answer,
          explain: p.explain
        };
      } else {
        if (p.tries_left <= 0) {
          p.settled = true;
          p.is_correct = false;
          return {
            correct: false,
            settled: true,
            tries_left: 0,
            answer: p.answer,
            explain: p.explain
          };
        }
        return {
          correct: false,
          settled: false,
          tries_left: p.tries_left
        };
      }
    }
  );
}

// 8. POST /api/check
export async function postCheck(
  id: string,
  code: string,
  files?: Record<string, string>
): Promise<CheckResult> {
  return apiRequest<CheckResult>(
    '/api/check',
    {
      method: 'POST',
      body: JSON.stringify({ id, code, files })
    },
    () => {
      const c = localCases[id];
      // Heuristic evaluation for mock mode simulation
      const containsReturn = code.includes('return');
      const containsFreq = code.includes('freq') || code.includes('100');
      const containsPass = code.includes('pass');

      if (!containsReturn || containsPass || !containsFreq) {
        return {
          passed: false,
          attempt_count: 2,
          message:
            'AssertionError: Missing active frequencies. Test case failed for Ghost-X (freq 88.4 was excluded or returned empty). Check your filter threshold (freq >= 100.0) and verification flag.'
        };
      }

      // Successful pass
      const isDictComp = code.includes('{') && code.includes('for') && code.includes('in') && code.includes('if');
      const variantsEarned = isDictComp
        ? [{ id: 'dict_comp', label: 'The Sleek Operator (Dict Comprehension)', bonus_xp: 40 }]
        : [];

      const xpSolve = 120;
      let totalGained = xpSolve + variantsEarned.reduce((acc, v) => acc + v.bonus_xp, 0);

      const oldRank = localState.rank.name;
      localState.xp_into_rank += totalGained;
      localState.total_xp += totalGained;
      localState.cases_solved = Math.max(localState.cases_solved, 4);

      let rankUp = null;
      if (localState.xp_into_rank >= localState.xp_for_next) {
        rankUp = {
          old_rank: oldRank,
          new_rank: 'Field Investigator'
        };
        localState.rank = {
          name: 'Field Investigator',
          badge_icon: 'Search',
          level: 3
        };
        localState.xp_into_rank -= localState.xp_for_next;
        localState.xp_for_next = 1200;
      }

      if (c) {
        c.status = 'done';
        if (variantsEarned.length > 0) {
          c.methods_mastered = Math.min(c.methods_total, c.methods_mastered + 1);
          localState.methods_mastered += 1;
        }
      }

      // Unlock next case
      if (localCases['04_the_syndicate_boss']) {
        localCases['04_the_syndicate_boss'].status = 'current';
        localState.current_id = '04_the_syndicate_boss';
      }

      return {
        passed: true,
        message: 'All 6 hidden tests passed! Correct payload extraction confirmed.',
        attempt_count: 1,
        xp_solve: xpSolve,
        variants_earned: variantsEarned,
        variants_remaining: isDictComp
          ? [
              {
                id: 'filter_functional',
                label: 'The Functional Spy (filter & dict)',
                hint: 'Try refactoring using dict(filter(lambda ...)) for bonus XP.',
                bonus_xp: 60
              }
            ]
          : [
              {
                id: 'dict_comp',
                label: 'The Sleek Operator (Dict Comprehension)',
                hint: 'Rewrite your for-loop as a one-line dictionary comprehension.',
                bonus_xp: 40
              }
            ],
        achievements: [
          {
            id: 'wire_sniffer',
            title: 'Wire Tap Mastery',
            description: 'Cleaned encrypted wire payloads in under 3 minutes.',
            icon: 'Terminal',
            xp: 50
          }
        ],
        rank_up: rankUp,
        next_case_id: '04_the_syndicate_boss'
      };
    }
  );
}

// 9. POST /api/hint
export async function postHint(id: string): Promise<HintResult> {
  return apiRequest<HintResult>(
    '/api/hint',
    {
      method: 'POST',
      body: JSON.stringify({ id })
    },
    () => {
      const theCase = localCases[id];
      const used = (theCase?.hints_used || 0) + 1;
      if (theCase) {
        theCase.hints_used = used;
      }

      // Deduct XP penalty if not solved
      if (localState.xp_into_rank > 15) {
        localState.xp_into_rank -= 15;
      }

      if (used === 1) {
        return {
          hint_number: 1,
          hints_total: 3,
          text: 'Check `meta.get("verified") == True` and ensure `meta.get("freq", 0) >= 100.0`.',
          is_solution: false,
          xp_cost: 15
        };
      } else if (used === 2) {
        return {
          hint_number: 2,
          hints_total: 3,
          text: 'Make sure you are assigning to the result dictionary with `active[callsign] = meta["freq"]`.',
          is_solution: false,
          xp_cost: 25
        };
      } else {
        return {
          hint_number: 3,
          hints_total: 3,
          text: `SOLUTION REFERENCE:\nactive = {k: v["freq"] for k, v in telemetry_stream.items() if v.get("verified") and v.get("freq", 0) >= 100.0}\nreturn active`,
          is_solution: true,
          xp_cost: 50
        };
      }
    }
  );
}

// 10. POST /api/review/reveal
export async function postReviewReveal(key: string): Promise<{ answer: string }> {
  return apiRequest(
    '/api/review/reveal',
    {
      method: 'POST',
      body: JSON.stringify({ key })
    },
    () => {
      const item = localReviews.find((r) => r.key === key);
      if (item) {
        item.revealed = true;
        return { answer: item.answer || 'Consult the case notes.' };
      }
      return { answer: 'Answer unavailable.' };
    }
  );
}

// 11. POST /api/review/answer
export async function postReviewAnswer(
  key: string,
  correct: boolean
): Promise<{ next_interval_days: number; reviews_remaining: number }> {
  return apiRequest(
    '/api/review/answer',
    {
      method: 'POST',
      body: JSON.stringify({ key, correct })
    },
    () => {
      const idx = localReviews.findIndex((r) => r.key === key);
      let nextDays = 1;
      if (idx !== -1) {
        nextDays = correct ? localReviews[idx].interval_days * 2 + 1 : 1;
        localReviews.splice(idx, 1);
        localState.reviews_due = Math.max(0, localState.reviews_due - 1);
        if (correct) {
          localState.xp_into_rank += 25;
          localState.total_xp += 25;
        }
      }
      return {
        next_interval_days: nextDays,
        reviews_remaining: localReviews.length
      };
    }
  );
}

// 12. POST /api/note
export async function postNote(id: string, text: string): Promise<{ success: boolean }> {
  return apiRequest(
    '/api/note',
    {
      method: 'POST',
      body: JSON.stringify({ id, text })
    },
    () => {
      if (localCases[id]) {
        localCases[id].player_note = text;
      }
      return { success: true };
    }
  );
}

// 13. POST /api/reset
export async function postReset(): Promise<{ success: boolean; state: PlayerState }> {
  return apiRequest(
    '/api/reset',
    {
      method: 'POST',
      body: JSON.stringify({})
    },
    () => {
      localState = JSON.parse(JSON.stringify(initialMockState));
      localCases = JSON.parse(JSON.stringify(mockCases));
      localReviews = JSON.parse(JSON.stringify(mockReviews));
      localBadges = JSON.parse(JSON.stringify(mockBadges));
      localSyllabus = JSON.parse(JSON.stringify(initialMockSyllabus));
      return { success: true, state: localState };
    }
  );
}
