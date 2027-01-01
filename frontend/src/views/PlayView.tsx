/**
 * PlayView — immersive, staged, animated "play the mission" mode.
 *
 * The stages are assembled from the case's entry in components/game/caseGames.ts:
 *   Briefing → Predict (if the case has one) → Lab? → Compare? → Build → Victory
 * A case with no entry still gets the game flow, just without the lab/compare
 * stages — so Play mode works for all 69 missions, and enriching one is config.
 *
 * The Predict and Build stages call the REAL backend (postPredict / postCheck),
 * so progress, XP, badges and ranks are genuine. The Lab and Compare stages are
 * self-contained interactive teaching, no backend needed.
 */
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { CaseData, CheckResult } from '../types';
import { getCase, postPredict, postCheck } from '../services/api';
import { CodeEditor } from '../components/CodeEditor';
import { ThresholdLab } from '../components/game/ThresholdLab';
import { DepthLab } from '../components/game/DepthLab';
import { LeakLab } from '../components/game/LeakLab';
import { CostLab } from '../components/game/CostLab';
import { KMeansLab } from '../components/game/KMeansLab';
import { PcaLab } from '../components/game/PcaLab';
import {
  Confetti, XpBurst, Mascot, Mood, Typewriter, StageProgress, GameButton, MetricBar,
} from '../components/game/GameKit';
import { CaseGame, CompareConfig, PredictChip, gameFor } from '../components/game/caseGames';
import { X, ArrowRight, Trophy, Lightbulb } from 'lucide-react';

interface PlayViewProps {
  caseId: string;
  onRefreshState: () => void;
  onNavigate: (hash: string) => void;
  onShowToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

type StageId = 'intro' | 'predict' | 'lab' | 'compare' | 'build' | 'victory';

const reduceMotion = () =>
  typeof localStorage !== 'undefined' && localStorage.getItem('vidya_reduce_motion') === 'true';

export const PlayView: React.FC<PlayViewProps> = ({ caseId, onRefreshState, onNavigate, onShowToast }) => {
  const [caseData, setCaseData] = useState<CaseData | null>(null);
  const [loading, setLoading] = useState(true);
  const [stage, setStage] = useState<StageId>('intro');
  const [confetti, setConfetti] = useState(0);
  const [reward, setReward] = useState<CheckResult | null>(null);
  const reduce = reduceMotion();

  useEffect(() => {
    let alive = true;
    setLoading(true);
    getCase(caseId)
      .then((d) => { if (alive) { setCaseData(d); setLoading(false); } })
      .catch((e) => { if (alive) { onShowToast(e.message || 'Failed to load mission', 'error'); setLoading(false); } });
    return () => { alive = false; };
  }, [caseId]); // eslint-disable-line

  // What this case offers beyond the generic flow (see components/game/caseGames.ts).
  const game: CaseGame | undefined = caseData ? gameFor(caseData.number) : undefined;

  // The ordered stages for this case, built from the registry.
  const stages: StageId[] = useMemo(() => {
    if (!caseData) return ['intro'];
    const s: StageId[] = ['intro'];
    if (caseData.predict) s.push('predict');
    if (game?.lab) s.push('lab');
    if (game?.compare) s.push('compare');
    s.push('build', 'victory');
    return s;
  }, [caseData, game]);

  const stageLabels: Record<StageId, string> = {
    intro: 'Briefing', predict: 'Predict', lab: 'Lab', compare: 'Compare', build: 'Build', victory: 'Solved',
  };
  const activeIdx = Math.max(0, stages.indexOf(stage));

  const go = (next: StageId) => {
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    setStage(next);
  };
  const advance = () => {
    const i = stages.indexOf(stage);
    if (i >= 0 && i + 1 < stages.length) go(stages[i + 1]);
  };

  const fireConfetti = () => setConfetti((c) => c + 1);

  if (loading) {
    return (
      <div className="flex min-h-[70vh] flex-col items-center justify-center gap-4">
        <div className="vdy-float text-5xl">🕵️</div>
        <p className="font-mono text-sm text-ink-muted">Loading mission #{caseId}…</p>
      </div>
    );
  }
  if (!caseData) {
    return (
      <div className="rounded-2xl border border-agency-700 bg-agency-900 p-8 text-center">
        <p className="text-ink-secondary">Could not load this mission.</p>
        <GameButton tone="slate" className="mt-4" onClick={() => onNavigate('#/syllabus')}>Back to map</GameButton>
      </div>
    );
  }

  const trans = reduce
    ? { duration: 0 }
    : { type: 'spring' as const, stiffness: 260, damping: 26 };

  return (
    <div className={`${reduce ? 'reduce-motion' : ''} relative mx-auto max-w-4xl`}>
      <Confetti fire={confetti} />

      {/* Top bar: exit + progress */}
      <div className="sticky top-0 z-30 -mx-4 mb-6 flex items-center justify-between gap-3 border-b border-agency-700 bg-agency-950/85 px-4 py-3 backdrop-blur">
        <button
          onClick={() => onNavigate('#/')}
          className="flex items-center gap-1.5 rounded-xl px-2.5 py-1.5 text-xs font-semibold text-ink-muted hover:bg-agency-800 hover:text-ink-primary"
        >
          <X className="h-4 w-4" /> Exit
        </button>
        <StageProgress labels={stages.filter((s) => s !== 'victory').map((s) => stageLabels[s])} active={activeIdx} />
        <div className="hidden w-14 sm:block" />
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={stage}
          initial={{ opacity: 0, x: reduce ? 0 : 40 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: reduce ? 0 : -40 }}
          transition={trans}
        >
          {stage === 'intro' && <IntroStage caseData={caseData} onStart={advance} />}
          {stage === 'predict' && (
            <PredictStage caseData={caseData} chips={game?.predictChips} onRefreshState={onRefreshState}
              onShowToast={onShowToast} fireConfetti={fireConfetti} onContinue={advance} />
          )}
          {stage === 'lab' && game?.lab && (
            <LabStage kind={game.lab} fireConfetti={fireConfetti} onContinue={advance} />
          )}
          {stage === 'compare' && game?.compare && (
            <CompareStage config={game.compare} fireConfetti={fireConfetti} onContinue={advance} />
          )}
          {stage === 'build' && (
            <BuildStage caseData={caseData} onRefreshState={onRefreshState} onShowToast={onShowToast}
              onSolved={(res) => { setReward(res); fireConfetti(); advance(); }} />
          )}
          {stage === 'victory' && (
            <VictoryStage caseData={caseData} reward={reward} victoryLine={game?.victoryLine}
              fireConfetti={fireConfetti} onNavigate={onNavigate} />
          )}
        </motion.div>
      </AnimatePresence>
    </div>
  );
};

/* ============================================================ Stage: Intro  */

const IntroStage: React.FC<{ caseData: CaseData; onStart: () => void }> = ({ caseData, onStart }) => {
  const [ready, setReady] = useState(false);
  const [skipped, setSkipped] = useState(false);
  return (
    <div className="relative overflow-hidden rounded-3xl border border-agency-700 bg-gradient-to-br from-agency-900 via-agency-850 to-agency-800 p-6 sm:p-10">
      <div className="pointer-events-none absolute -right-16 -top-16 h-72 w-72 rounded-full bg-amber-500/10 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-20 -left-10 h-72 w-72 rounded-full bg-purple-500/10 blur-3xl" />

      <div className="relative space-y-6">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-amber-400">
          <span className="rounded-full bg-amber-500/15 px-3 py-1">{caseData.chapter_title}</span>
          <span className="rounded-full bg-agency-800 px-3 py-1 text-ink-muted">Case #{caseData.number}</span>
        </div>

        <h1 className="text-3xl font-black tracking-tight text-ink-primary sm:text-4xl">{caseData.title}</h1>

        <div className="flex items-start gap-4">
          <div className="shrink-0"><Mascot mood="thinking" /></div>
          <div
            onClick={() => { setSkipped(true); setReady(true); }}
            className="relative cursor-pointer rounded-2xl rounded-tl-sm border border-agency-700 bg-agency-950/60 p-4 text-sm leading-relaxed text-ink-secondary"
          >
            {skipped ? caseData.story : <Typewriter text={caseData.story} speed={9} onDone={() => setReady(true)} />}
            {!ready && (
              <span className="mt-2 block text-[11px] font-semibold text-ink-subtle">tap to skip ⏭</span>
            )}
          </div>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {caseData.concepts.slice(0, 8).map((c) => (
            <span key={c} className="rounded-md border border-agency-700 bg-agency-850 px-2.5 py-0.5 font-mono text-xs text-ink-secondary">{c}</span>
          ))}
        </div>

        <div className={`transition-opacity duration-500 ${ready ? 'opacity-100' : 'opacity-40'}`}>
          <GameButton onClick={onStart} size="lg" className="vdy-glow">
            ▶ Start mission
          </GameButton>
        </div>
      </div>
    </div>
  );
};

/* ========================================================== Stage: Predict  */

const PredictStage: React.FC<{
  caseData: CaseData;
  chips?: PredictChip[];
  onRefreshState: () => void;
  onShowToast: (m: string, t?: 'success' | 'error' | 'info') => void;
  fireConfetti: () => void;
  onContinue: () => void;
}> = ({ caseData, chips, onRefreshState, onShowToast, fireConfetti, onContinue }) => {
  const predict = caseData.predict!;
  const [picked, setPicked] = useState<string | null>(null);
  const [settled, setSettled] = useState(predict.settled);
  const [correct, setCorrect] = useState<boolean | undefined>(predict.is_correct);
  const [answer, setAnswer] = useState(predict.answer);
  const [explain, setExplain] = useState(predict.explain);
  const [textGuess, setTextGuess] = useState('');
  const [busy, setBusy] = useState(false);

  const submit = async (guess: string) => {
    if (busy || !guess.trim()) return;
    setBusy(true);
    setPicked(guess);
    try {
      const res = await postPredict(caseData.id, guess);
      setSettled(res.settled);
      setCorrect(res.correct);
      if (res.answer) setAnswer(res.answer);
      if (res.explain) setExplain(res.explain);
      if (res.correct) {
        fireConfetti();
        onShowToast(res.xp_gained ? `Nailed it! +${res.xp_gained} XP` : 'Nailed it!', 'success');
        onRefreshState();
      }
      else if (res.settled) { onShowToast('Round over — read why.', 'info'); onRefreshState(); }
      else { onShowToast(`Not quite — ${res.tries_left} tries left.`, 'error'); }
    } catch (e: any) {
      onShowToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const mood: Mood = settled ? (correct ? 'happy' : 'alert') : 'thinking';

  return (
    <div className="space-y-5">
      <div className="flex items-center gap-3">
        <Mascot mood={mood} size="sm" say={settled ? (correct ? 'Told you!' : 'Gotcha — the trap!') : 'Trace it in your head. No running.'} />
      </div>

      <div className="rounded-3xl border border-amber-500/40 bg-agency-900 p-6">
        <div className="mb-2 text-xs font-bold uppercase tracking-widest text-amber-400">Predict the outcome</div>
        <pre className="overflow-x-auto rounded-2xl border border-agency-700 bg-agency-paper p-4 font-mono text-sm text-ink-primary whitespace-pre-wrap">{predict.code}</pre>

        {!settled ? (
          chips ? (
            <div className={`mt-5 grid gap-3 ${chips.length > 2 ? 'grid-cols-2 sm:grid-cols-4' : 'grid-cols-2'}`}>
              {chips.map((c) => (
                <button
                  key={c.value}
                  disabled={busy}
                  onClick={() => submit(c.value)}
                  className={`rounded-2xl border-2 py-5 text-xl font-black transition-all active:scale-95 disabled:opacity-60 sm:text-2xl ${
                    picked === c.value ? 'border-amber-400 bg-amber-400/15' : 'border-agency-700 bg-agency-850 hover:border-amber-400/60 hover:bg-agency-800'
                  } text-ink-primary`}
                >
                  {c.label}
                </button>
              ))}
            </div>
          ) : (
            <form onSubmit={(e) => { e.preventDefault(); submit(textGuess); }} className="mt-5 flex gap-2">
              <input
                value={textGuess}
                onChange={(e) => setTextGuess(e.target.value)}
                placeholder="your answer…"
                className="flex-1 rounded-2xl border border-agency-700 bg-agency-paper px-4 py-3 font-mono text-sm text-ink-primary focus:outline-none focus:ring-2 focus:ring-amber-400/40"
              />
              <GameButton disabled={busy || !textGuess.trim()}>Submit</GameButton>
            </form>
          )
        ) : (
          <div className={`mt-5 rounded-2xl border p-4 ${correct ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-rose-500/40 bg-rose-500/10'}`}>
            <div className={`text-sm font-extrabold ${correct ? 'text-emerald-400' : 'text-rose-400'}`}>
              {correct ? '✓ Correct' : '✗ Not this time'} — answer: {answer}
            </div>
            <p className="mt-1 text-sm leading-relaxed text-ink-secondary">{explain}</p>
          </div>
        )}
      </div>

      {settled && (
        <div className="flex justify-end">
          <GameButton onClick={onContinue} tone="emerald" size="lg">Continue →</GameButton>
        </div>
      )}
    </div>
  );
};

/* ============================================================== Stage: Lab  */

const LAB_COPY = {
  threshold: {
    title: '🔬 The Threshold Lab',
    sub: 'A missed cancer ≠ a false alarm. Tune the line between them.',
    sayIdle: 'Accuracy lied. Let\u2019s see precision vs recall for real.',
    sayDone: 'You felt the trade-off. That\u2019s the whole lesson.',
  },
  depth: {
    title: '🌳 The Depth Lab',
    sub: 'Watch a real tree go from too simple, to just right, to memorising the noise.',
    sayIdle: 'Drag the depth. Watch the two scores pull apart.',
    sayDone: 'The best tree was one of the simplest. That\u2019s the lesson.',
  },
  leak: {
    title: '🚩 The Leak Lab',
    sub: 'The data is pure noise. Your job is to make it look like a 92% model.',
    sayIdle: 'Nothing to predict in here. So where does 92% come from?',
    sayDone: 'You built the lie yourself. Now you\u2019ll always spot it.',
  },
  cost: {
    title: '💷 The Cost Lab',
    sub: 'Stop reading accuracy. Read the bill the bank actually pays.',
    sayIdle: 'A missed fraud is £500. A blocked card is £20. Find the cheapest line.',
    sayDone: 'You optimised money, not a percentage. That\u2019s the job.',
  },
  kmeans: {
    title: '📍 The Clustering Lab',
    sub: 'Two rules, repeated until nothing moves. No labels, no answer key.',
    sayIdle: 'Assign, then move. Step it and watch the inertia fall.',
    sayDone: 'It found the three groups with nobody telling it the answer.',
  },
  pca: {
    title: '🗜️ The Compression Lab',
    sub: '64 pixels in. How few numbers can you keep and still read the digit?',
    sayIdle: 'Drag it down until the digit dies. Then bring it back.',
    sayDone: 'A quarter of the numbers, all of the meaning.',
  },
} as const;

const LabStage: React.FC<{
  kind: 'threshold' | 'depth' | 'leak' | 'cost' | 'kmeans' | 'pca';
  fireConfetti: () => void;
  onContinue: () => void;
}> = ({ kind, fireConfetti, onContinue }) => {
  const [solved, setSolved] = useState(false);
  const copy = LAB_COPY[kind];
  const onSolved = () => { if (!solved) { setSolved(true); fireConfetti(); } };

  return (
    <div className="space-y-5">
      <div className="flex items-center gap-3">
        <Mascot mood={solved ? 'happy' : 'thinking'} size="sm" say={solved ? copy.sayDone : copy.sayIdle} />
      </div>
      <div>
        <h2 className="text-2xl font-black text-ink-primary">{copy.title}</h2>
        <p className="text-sm text-ink-secondary">{copy.sub}</p>
      </div>
      {kind === 'threshold' && <ThresholdLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
      {kind === 'depth' && <DepthLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
      {kind === 'leak' && <LeakLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
      {kind === 'cost' && <CostLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
      {kind === 'kmeans' && <KMeansLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
      {kind === 'pca' && <PcaLab solved={solved} onSolved={onSolved} onContinue={onContinue} />}
    </div>
  );
};

/* ========================================================== Stage: Compare  */

const CompareStage: React.FC<{
  config: CompareConfig;
  fireConfetti: () => void;
  onContinue: () => void;
}> = ({ config, fireConfetti, onContinue }) => {
  const [chosen, setChosen] = useState<string | null>(null);
  const [revealed, setRevealed] = useState(false);
  const choice = config.contenders.find((c) => c.id === chosen);
  const right = choice?.ship;
  const okish = !!choice?.acceptable;
  /** 'good' | 'fair' | 'bad' — a defensible runner-up is never shown as a blunder. */
  const grade: 'good' | 'fair' | 'bad' = right ? 'good' : okish ? 'fair' : 'bad';
  const GRADE = {
    good: { border: 'border-emerald-500/50', bg: 'bg-emerald-500/10', text: 'text-emerald-400', title: '✓ Good call' },
    fair: { border: 'border-amber-500/50', bg: 'bg-amber-500/10', text: 'text-amber-400', title: '≈ Also defensible' },
    bad: { border: 'border-rose-500/50', bg: 'bg-rose-500/10', text: 'text-rose-400', title: '✗ Risky ship' },
  }[grade];

  return (
    <div className="space-y-5">
      <div className="flex items-center gap-3">
        <Mascot
          mood={chosen ? (right ? 'proud' : okish ? 'happy' : 'alert') : 'thinking'}
          size="sm"
          say={
            chosen
              ? right
                ? 'Exactly how a professional reads this.'
                : okish
                ? 'Reasonable — here\u2019s the nuance.'
                : 'Tempting — but read the verdict.'
              : 'Compare them properly before you commit.'
          }
        />
      </div>
      <div>
        <h2 className="text-2xl font-black text-ink-primary">⚔️ {config.heading}</h2>
        <p className="text-sm text-ink-secondary">{config.sub}</p>
      </div>

      <div className={`grid gap-4 ${config.contenders.length === 3 ? 'md:grid-cols-3' : 'md:grid-cols-2'}`}>
        {config.contenders.map((c) => {
          const picked = chosen === c.id;
          return (
            <button
              key={c.id}
              onClick={() => {
                if (!chosen) {
                  setChosen(c.id);
                  setRevealed(true);
                  if (c.ship) fireConfetti();
                }
              }}
              disabled={!!chosen}
              className={`flex flex-col gap-3 rounded-3xl border-2 p-5 text-left transition-all ${
                picked
                  ? c.ship
                    ? 'border-emerald-500 bg-emerald-500/10'
                    : c.acceptable
                    ? 'border-amber-500 bg-amber-500/10'
                    : 'border-rose-500 bg-rose-500/10'
                  : chosen
                  ? 'border-agency-700 bg-agency-900 opacity-60'
                  : 'border-agency-700 bg-agency-900 hover:border-amber-400/60 hover:bg-agency-850'
              }`}
            >
              <div className="flex items-start gap-2">
                <span className="text-3xl leading-none">{c.emoji}</span>
                <span className="font-extrabold leading-tight text-ink-primary">{c.name}</span>
              </div>

              {/* The seductive tag — the reason the wrong answer looks right. */}
              {c.badge && (
                <span className="self-start rounded-full border border-amber-500/40 bg-amber-500/15 px-2.5 py-0.5 text-[10px] font-black tracking-wide text-amber-300">
                  {c.badge}
                </span>
              )}

              <p className="text-xs text-ink-muted">{c.blurb}</p>

              <div className="space-y-2">
                {c.metrics.map((m) => (
                  <div key={m.label}>
                    <div className="mb-1 flex items-baseline justify-between gap-2">
                      <span className="text-[11px] font-bold uppercase tracking-wide text-ink-secondary">{m.label}</span>
                      <span className="font-mono text-sm font-extrabold tabular-nums text-ink-primary">{m.display}</span>
                    </div>
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-agency-800">
                      <div
                        className="vdy-bar-fill h-full rounded-full"
                        style={{
                          width: `${Math.max(0, Math.min(100, m.pct))}%`,
                          background: {
                            emerald: 'var(--accent-emerald)',
                            amber: 'var(--accent-amber)',
                            rose: 'var(--accent-rose)',
                            blue: 'var(--accent-blue)',
                          }[m.tone],
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {!chosen && <div className="mt-1 text-center text-xs font-bold text-amber-400">Tap to ship this one</div>}
            </button>
          );
        })}
      </div>

      {choice && (
        <div className={`vdy-rise space-y-3 rounded-3xl border p-5 ${GRADE.border} ${GRADE.bg}`}>
          <div className={`text-sm font-extrabold ${GRADE.text}`}>
            {GRADE.title} — {choice.name}
          </div>
          <p className="text-sm leading-relaxed text-ink-secondary">{choice.verdict}</p>

          {/* Every other approach, so one tap still teaches all of them. */}
          {revealed && (
            <div className="space-y-2 border-t border-agency-700/60 pt-3">
              <div className="text-[11px] font-black uppercase tracking-widest text-ink-muted">The others</div>
              {config.contenders
                .filter((c) => c.id !== choice.id)
                .map((c) => (
                  <div key={c.id} className="rounded-xl border border-agency-700 bg-agency-950/50 p-3">
                    <div className="text-xs font-bold text-ink-primary">
                      {c.emoji} {c.name}
                      {c.ship && <span className="text-emerald-400"> — the one to ship</span>}
                      {!c.ship && c.acceptable && <span className="text-amber-400"> — also defensible</span>}
                    </div>
                    <p className="mt-0.5 text-[11px] leading-relaxed text-ink-muted">{c.verdict}</p>
                  </div>
                ))}
            </div>
          )}

          <p className="rounded-xl bg-agency-950/50 p-3 text-xs leading-relaxed text-ink-secondary">
            💡 {config.lesson}
          </p>

          <div className="flex justify-end">
            <GameButton onClick={onContinue} tone="emerald" size="lg">{config.ctaLabel}</GameButton>
          </div>
        </div>
      )}
    </div>
  );
};

/* ============================================================ Stage: Build  */

const BuildStage: React.FC<{
  caseData: CaseData;
  onRefreshState: () => void;
  onShowToast: (m: string, t?: 'success' | 'error' | 'info') => void;
  onSolved: (res: CheckResult) => void;
}> = ({ caseData, onRefreshState, onShowToast, onSolved }) => {
  const [workingFiles, setWorkingFiles] = useState<Record<string, string>>({ ...caseData.files });
  const [checking, setChecking] = useState(false);
  const [result, setResult] = useState<CheckResult | null>(null);
  const [shake, setShake] = useState(0);
  const solvedRef = useRef(false);

  const run = async () => {
    if (checking) return;
    setChecking(true);
    const main = workingFiles['mission.py'] || caseData.files['mission.py'] || '';
    const others = { ...workingFiles }; delete others['mission.py'];
    try {
      const res = await postCheck(caseData.id, main, others);
      setResult(res);
      onRefreshState();
      if (res.passed) {
        if (!solvedRef.current) {
          solvedRef.current = true;
          onShowToast('Mission solved!', 'success');
          setTimeout(() => onSolved(res), 650);
        }
      } else {
        setShake((s) => s + 1);
        onShowToast('Tests failed — read the diagnostics.', 'error');
      }
    } catch (e: any) {
      onShowToast(e.message || 'Check failed', 'error');
    } finally {
      setChecking(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center gap-3">
        <Mascot mood={checking ? 'thinking' : result?.passed ? 'proud' : 'idle'} size="sm"
          say="Now make it real. Write the functions, run the hidden tests." />
      </div>
      <div>
        <h2 className="text-2xl font-black text-ink-primary">🧩 Build &amp; deploy</h2>
        <p className="text-sm text-ink-secondary">Fill in the mission file. <kbd className="rounded bg-agency-800 px-1.5 py-0.5 font-mono text-xs">Ctrl+Enter</kbd> runs the checks.</p>
      </div>

      {/* NB: never key/remount this subtree — it would reset the editor and drop the caret. */}
      <div className="min-h-[460px]">
        <CodeEditor
          caseId={caseData.id}
          files={caseData.files}
          readonlyFiles={caseData.readonly_files}
          onCodeChange={(f, c) => setWorkingFiles((p) => ({ ...p, [f]: c }))}
          onRunChecks={run}
          isChecking={checking}
        />
      </div>

      {result && !result.passed && (
        <div key={shake} className="vdy-shake rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4">
          <div className="text-xs font-bold uppercase tracking-wide text-rose-400">Attempt #{result.attempt_count} — not yet</div>
          <pre className="mt-2 overflow-x-auto whitespace-pre-wrap font-mono text-xs text-rose-300">{result.message}</pre>
        </div>
      )}

      <div className="rounded-2xl border border-agency-700 bg-agency-850 p-3 text-xs text-ink-muted">
        <Lightbulb className="mr-1 inline h-3.5 w-3.5 text-amber-400" />
        Stuck? The hints live in the classic case view — but try the lab's intuition first.
      </div>
    </div>
  );
};

/* ========================================================== Stage: Victory  */

const VictoryStage: React.FC<{
  caseData: CaseData; reward: CheckResult | null; victoryLine?: string;
  fireConfetti: () => void; onNavigate: (h: string) => void;
}> = ({ caseData, reward, victoryLine, fireConfetti, onNavigate }) => {
  const [xpTick] = useState(1);
  useEffect(() => { fireConfetti(); const t = setTimeout(fireConfetti, 700); return () => clearTimeout(t); }, []); // eslint-disable-line

  const totalXp =
    (reward?.xp_solve ?? 0) +
    (reward?.variants_earned ?? []).reduce((s, v) => s + (v.bonus_xp || 0), 0) +
    (reward?.achievements ?? []).reduce((s, a) => s + (a.xp || 0), 0);

  return (
    <div className="relative overflow-hidden rounded-3xl border border-amber-500/40 bg-gradient-to-br from-agency-900 via-agency-850 to-agency-900 p-8 text-center">
      <div className="pointer-events-none absolute inset-0 opacity-30">
        <div className="vdy-float-slow absolute left-10 top-10 h-40 w-40 rounded-full bg-amber-500/20 blur-3xl" />
        <div className="vdy-float-slow absolute bottom-6 right-8 h-40 w-40 rounded-full bg-purple-500/20 blur-3xl" />
      </div>
      <div className="relative space-y-5">
        <motion.div
          initial={{ scale: 0, rotate: -20 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ type: 'spring', stiffness: 220, damping: 12 }}
          className="mx-auto grid h-24 w-24 place-items-center rounded-3xl border-2 border-amber-400/70 bg-amber-400/10"
        >
          <Trophy className="h-12 w-12 text-amber-400" />
        </motion.div>

        <div className="relative inline-block">
          {totalXp > 0 && <XpBurst amount={totalXp} trigger={xpTick} />}
          <h1 className="text-4xl font-black tracking-tight text-ink-primary">Mission solved!</h1>
        </div>

        {/* Real rewards from the engine */}
        {reward && (
          <div className="flex flex-wrap justify-center gap-2">
            {reward.xp_solve ? (
              <span className="vdy-pop rounded-full border border-emerald-500/40 bg-emerald-500/15 px-3 py-1 text-xs font-extrabold text-emerald-300">
                +{reward.xp_solve} solve XP
              </span>
            ) : null}
            {(reward.variants_earned ?? []).map((v) => (
              <span key={v.id} className="vdy-pop rounded-full border border-amber-500/40 bg-amber-500/15 px-3 py-1 text-xs font-extrabold text-amber-300">
                ✦ +{v.bonus_xp} XP · {v.label}
              </span>
            ))}
            {(reward.achievements ?? []).map((a) => (
              <span key={a.id} className="vdy-pop rounded-full border border-purple-500/40 bg-purple-500/15 px-3 py-1 text-xs font-extrabold text-purple-300">
                🏅 {a.title} (+{a.xp} XP)
              </span>
            ))}
          </div>
        )}

        {reward?.rank_up && (
          <motion.div
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.35, type: 'spring', stiffness: 200, damping: 14 }}
            className="mx-auto max-w-sm rounded-2xl border border-amber-500/50 bg-amber-500/15 p-4"
          >
            <div className="text-[11px] font-black uppercase tracking-widest text-amber-300">Promotion</div>
            <div className="text-sm font-bold text-ink-primary">
              {reward.rank_up.old_rank} → <span className="underline decoration-amber-400">{reward.rank_up.new_rank}</span>
            </div>
          </motion.div>
        )}

        {/* Methods still to master — the "understand it every way" loop */}
        {(reward?.variants_remaining ?? []).length > 0 && (
          <div className="mx-auto max-w-lg rounded-2xl border border-agency-700 bg-agency-950/60 p-4 text-left">
            <div className="mb-2 text-xs font-black uppercase tracking-widest text-amber-400">
              Same case, different brain — {(reward?.variants_remaining ?? []).length} method(s) left
            </div>
            {(reward?.variants_remaining ?? []).map((v) => (
              <div key={v.id} className="flex items-center justify-between gap-3 border-t border-agency-800 py-2 first:border-0">
                <div>
                  <div className="text-xs font-bold text-ink-primary">{v.label}</div>
                  <div className="text-[11px] text-ink-muted">{v.hint}</div>
                </div>
                <span className="whitespace-nowrap text-xs font-black text-amber-400">+{v.bonus_xp} XP</span>
              </div>
            ))}
            <p className="mt-2 text-[11px] text-ink-muted">
              Rewrite your solution each way and run the checks again — that's how it really sticks.
            </p>
          </div>
        )}
        <p className="mx-auto max-w-md text-sm text-ink-secondary">
          {victoryLine ??
            'You worked the case from intuition to working code, and the hidden tests agree. That understanding is the real reward.'}
        </p>

        <div className="mx-auto flex max-w-md flex-wrap justify-center gap-2">
          {caseData.concepts.slice(0, 6).map((c) => (
            <span key={c} className="vdy-pop rounded-full border border-emerald-500/40 bg-emerald-500/10 px-3 py-1 text-xs font-bold text-emerald-300">
              ✓ {c}
            </span>
          ))}
        </div>

        <div className="flex flex-wrap items-center justify-center gap-3 pt-2">
          {caseData.next_case_id && (
            <GameButton onClick={() => onNavigate(`#/play/${caseData.next_case_id}`)} size="lg">
              Next mission <ArrowRight className="h-5 w-5" />
            </GameButton>
          )}
          <GameButton tone="slate" onClick={() => onNavigate(`#/case/${caseData.id}`)}>
            Review in classic view
          </GameButton>
          <GameButton tone="slate" onClick={() => onNavigate('#/')}>Back to HQ</GameButton>
        </div>
      </div>
    </div>
  );
};
