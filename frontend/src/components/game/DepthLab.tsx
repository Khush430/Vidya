/**
 * DepthLab — the interactive heart of Case 55 (trees, forests, overfitting).
 *
 * Drag max_depth and watch a real decision tree go from underfitting to
 * memorising. Everything drawn here is genuine scikit-learn output, precomputed
 * from the case's own data (make_moons 600 pts, noise 0.35, seed 0) — the
 * boundaries are the actual predictions of
 * DecisionTreeClassifier(max_depth=d, random_state=0) over a 64x64 grid.
 *
 * Regenerate data/case55.json from the repo root with:
 *     python tools/export_case55_lab.py
 *
 * Because trees split on one axis at a time, the boundary renders as crisp
 * rectangles — the shape of the algorithm itself, visible on screen.
 *
 * The gate mirrors the mission's own best_depth(): advance by finding the depth
 * with the highest TEST accuracy, not the highest training accuracy.
 */
import React, { useEffect, useMemo, useRef, useState } from 'react';
import data from './data/case55.json';
import { GameButton } from './GameKit';

type Model = { depth: number | null; label: string; leaves: number; trainAcc: number; testAcc: number; grid: string };

const MODELS = data.models as Model[];
const RES = data.res as number;
const BEST_TEST = Math.max(...MODELS.map((m) => m.testAcc));

/* ------------------------------------------------------------- the canvas  */

const BoundaryCanvas: React.FC<{ grid: string; showTest: boolean }> = ({ grid, showTest }) => {
  const ref = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;

    const W = cv.width;
    const cell = W / RES;

    // 1. the decision regions, straight from the model's predictions
    for (let r = 0; r < RES; r++) {
      for (let c = 0; c < RES; c++) {
        const v = grid.charCodeAt(r * RES + c) - 48;
        ctx.fillStyle = v === 1 ? 'rgba(168,85,247,0.30)' : 'rgba(16,185,129,0.26)';
        ctx.fillRect(Math.floor(c * cell), Math.floor(r * cell), Math.ceil(cell), Math.ceil(cell));
      }
    }

    // 2. the data points on top
    const { x0, x1, y0, y1 } = data.bounds;
    const px = (x: number) => ((x - x0) / (x1 - x0)) * W;
    const py = (y: number) => W - ((y - y0) / (y1 - y0)) * W;

    const draw = (pts: number[][], outlined: boolean) => {
      for (const [x, y, lab] of pts) {
        ctx.beginPath();
        ctx.arc(px(x), py(y), outlined ? 3.6 : 2.6, 0, Math.PI * 2);
        ctx.fillStyle = lab === 1 ? '#c084fc' : '#34d399';
        ctx.fill();
        if (outlined) {
          ctx.lineWidth = 1.8;
          ctx.strokeStyle = '#f8fafc';
          ctx.stroke();
        }
      }
    };

    draw(data.train as number[][], false);
    if (showTest) draw(data.test as number[][], true);
  }, [grid, showTest]);

  return (
    <canvas
      ref={ref}
      width={420}
      height={420}
      className="aspect-square w-full rounded-2xl border border-agency-700 bg-agency-950"
    />
  );
};

/* -------------------------------------------------------- the curve chart  */

const AccuracyCurve: React.FC<{ idx: number }> = ({ idx }) => {
  const W = 300, H = 120, PAD = 26;
  const xs = MODELS.map((_, i) => PAD + (i * (W - PAD * 2)) / (MODELS.length - 1));
  const lo = 65, hi = 102;
  const yOf = (v: number) => H - PAD - ((v - lo) / (hi - lo)) * (H - PAD * 1.4);
  const path = (key: 'trainAcc' | 'testAcc') =>
    MODELS.map((m, i) => `${i === 0 ? 'M' : 'L'}${xs[i].toFixed(1)},${yOf(m[key]).toFixed(1)}`).join(' ');

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Train and test accuracy by depth">
      <path d={path('trainAcc')} fill="none" stroke="var(--accent-amber)" strokeWidth={2.5} />
      <path d={path('testAcc')} fill="none" stroke="var(--accent-emerald)" strokeWidth={2.5} />
      {MODELS.map((m, i) => (
        <g key={m.label}>
          <circle cx={xs[i]} cy={yOf(m.trainAcc)} r={i === idx ? 4.5 : 2.5} fill="var(--accent-amber)" />
          <circle cx={xs[i]} cy={yOf(m.testAcc)} r={i === idx ? 4.5 : 2.5} fill="var(--accent-emerald)" />
          <text x={xs[i]} y={H - 6} textAnchor="middle" fontSize={9} fill="var(--text-muted)">{m.label}</text>
        </g>
      ))}
      <line x1={xs[idx]} y1={8} x2={xs[idx]} y2={H - PAD + 4} stroke="var(--text-subtle)" strokeDasharray="3 3" strokeWidth={1} />
      <text x={PAD} y={12} fontSize={9} fill="var(--accent-amber)">train</text>
      <text x={PAD + 34} y={12} fontSize={9} fill="var(--accent-emerald)">test</text>
    </svg>
  );
};

/* ------------------------------------------------------------- the stage   */

export const DepthLab: React.FC<{
  solved: boolean;
  onSolved: () => void;
  onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [idx, setIdx] = useState(0);
  const [showForest, setShowForest] = useState(false);
  const [showTest, setShowTest] = useState(true);

  const m = MODELS[idx];
  const shown = showForest ? (data.forest as any) : m;
  const gap = +(shown.trainAcc - shown.testAcc).toFixed(1);
  const atBest = !showForest && m.testAcc >= BEST_TEST;

  useEffect(() => {
    if (atBest && !solved) onSolved();
  }, [atBest, solved, onSolved]);

  const verdict = useMemo(() => {
    if (showForest) return { tone: 'blue', text: '200 trees, each on a different sample. Same 100% training score as the deep tree — but it does not pay the overfitting price.' };
    if (m.depth === 1) return { tone: 'rose', text: 'Underfitting: one split cannot describe two moons. It is wrong on the training data too.' };
    if (m.testAcc >= BEST_TEST) return { tone: 'emerald', text: 'The sweet spot: the best score on unseen data, from one of the simplest trees here.' };
    if (gap > 12) return { tone: 'rose', text: 'Overfitting: training accuracy keeps climbing while test accuracy falls. It is learning the noise.' };
    return { tone: 'amber', text: 'Past the peak — extra depth is buying training accuracy that does not transfer.' };
  }, [showForest, m, gap]);

  return (
    <div className="space-y-5">
      <div className="grid gap-4 lg:grid-cols-[420px_1fr]">
        <div className="space-y-2">
          <BoundaryCanvas grid={shown.grid} showTest={showTest} />
          <div className="flex items-center justify-between text-[11px] text-ink-muted">
            <span>Regions = what the model predicts. Outlined dots = unseen test data.</span>
            <button
              onClick={() => setShowTest((v) => !v)}
              className="rounded-lg border border-agency-700 px-2 py-0.5 font-semibold hover:bg-agency-800"
            >
              {showTest ? 'Hide' : 'Show'} test
            </button>
          </div>
        </div>

        <div className="space-y-4">
          {/* depth control */}
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
            <div className="mb-3 flex items-end justify-between">
              <div>
                <div className="text-xs font-bold uppercase tracking-widest text-amber-400">max_depth</div>
                <div className="font-mono text-3xl font-extrabold text-ink-primary">
                  {showForest ? 'forest' : m.label === 'none' ? '∞' : m.label}
                </div>
              </div>
              <div className="text-right text-xs text-ink-muted">
                {showForest ? '200 trees' : `${m.leaves} leaves`}
              </div>
            </div>

            <input
              type="range"
              min={0}
              max={MODELS.length - 1}
              step={1}
              value={idx}
              disabled={showForest}
              onChange={(e) => setIdx(parseInt(e.target.value, 10))}
              className="vdy-range w-full disabled:opacity-40"
              aria-label="Tree depth"
            />
            <div className="mt-1 flex justify-between text-[11px] font-semibold text-ink-muted">
              <span>← too simple</span>
              <span>memorises everything →</span>
            </div>

            <button
              onClick={() => setShowForest((v) => !v)}
              className={`mt-4 w-full rounded-xl border-2 py-2 text-xs font-extrabold transition-all ${
                showForest
                  ? 'border-blue-400 bg-blue-500/15 text-blue-300'
                  : 'border-agency-700 bg-agency-850 text-ink-secondary hover:border-blue-400/60'
              }`}
            >
              🌲 {showForest ? 'Back to one tree' : 'Compare with a Random Forest'}
            </button>
          </div>

          {/* scores */}
          <div className="grid grid-cols-3 gap-2">
            <Score label="Train" value={shown.trainAcc} tone="amber" />
            <Score label="Test" value={shown.testAcc} tone="emerald" />
            <Score label="Gap" value={gap} tone={gap > 12 ? 'rose' : 'slate'} suffix="pts" />
          </div>

          <div className="rounded-2xl border border-agency-700 bg-agency-900 p-4">
            <AccuracyCurve idx={showForest ? idx : idx} />
          </div>

          <div
            className={`rounded-2xl border p-3 text-xs leading-relaxed ${
              {
                emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200',
                rose: 'border-rose-500/40 bg-rose-500/10 text-rose-200',
                amber: 'border-amber-500/40 bg-amber-500/10 text-amber-200',
                blue: 'border-blue-500/40 bg-blue-500/10 text-blue-200',
              }[verdict.tone as 'emerald' | 'rose' | 'amber' | 'blue']
            }`}
          >
            {verdict.text}
          </div>
        </div>
      </div>

      {/* gate */}
      <div
        className={`rounded-3xl border p-5 text-center transition-all ${
          solved ? 'vdy-pop border-emerald-500/50 bg-emerald-500/10' : 'border-agency-700 bg-agency-850'
        }`}
      >
        {solved ? (
          <>
            <div className="text-lg font-extrabold text-emerald-400">
              Found it — depth {MODELS.find((x) => x.testAcc >= BEST_TEST)!.label} wins on unseen data. 🎯
            </div>
            <p className="mx-auto mt-1 max-w-lg text-sm text-ink-secondary">
              The deepest tree scores <b>100%</b> on training and <b>{MODELS[MODELS.length - 1].testAcc}%</b> on
              test — a {(100 - MODELS[MODELS.length - 1].testAcc).toFixed(1)}-point gap. The best tree is one of
              the simplest. Train accuracy never told you that.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">
              Continue →
            </GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: find the depth with the highest <b className="text-emerald-400">test</b> accuracy.
            Ignore the training score — that is the trap.
          </div>
        )}
      </div>
    </div>
  );
};

const Score: React.FC<{ label: string; value: number; tone: 'amber' | 'emerald' | 'rose' | 'slate'; suffix?: string }> = ({
  label, value, tone, suffix = '%',
}) => {
  const tones = {
    amber: 'border-amber-500/40 bg-amber-500/10 text-amber-300',
    emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300',
    rose: 'border-rose-500/40 bg-rose-500/10 text-rose-300',
    slate: 'border-agency-700 bg-agency-850 text-ink-muted',
  }[tone];
  return (
    <div className={`rounded-2xl border p-3 text-center ${tones}`}>
      <div className="text-[10px] font-bold uppercase tracking-wider opacity-80">{label}</div>
      <div className="font-mono text-2xl font-extrabold tabular-nums">{value}{suffix}</div>
    </div>
  );
};
