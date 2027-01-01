/**
 * LeakLab — the interactive heart of Case 56 (cross-validation and leakage).
 *
 * The data is 60 rows x 2000 columns of pure Gaussian noise with random labels.
 * There is nothing to predict: the only honest score is chance, 50%. Yet the
 * consultant's process reports ~92%.
 *
 * The player controls how many columns the consultant is allowed to rummage
 * through, and watches the fake score climb while the honest score stays pinned
 * to chance. The mission is to commit the fraud yourself — push the reported
 * score past 90% on data that contains no signal whatsoever.
 *
 * Every number is real scikit-learn output on the case's own dataset and its own
 * KFold, measured by tools/export_case56_lab.py. Regenerate from the repo root:
 *     python tools/export_case56_lab.py
 */
import React, { useEffect, useState } from 'react';
import data from './data/case56.json';
import { GameButton } from './GameKit';

type Point = { cols: number; leaky: number; honest: number };
const CURVE = data.curve as Point[];
const CHANCE = 50;
const TARGET = 90;

/* --------------------------------------------------------------- chart     */

const LeakCurve: React.FC<{ idx: number }> = ({ idx }) => {
  const W = 340, H = 150, L = 30, B = 24;
  const xs = CURVE.map((_, i) => L + (i * (W - L - 10)) / (CURVE.length - 1));
  const lo = 30, hi = 100;
  const yOf = (v: number) => H - B - ((v - lo) / (hi - lo)) * (H - B - 12);
  const line = (key: 'leaky' | 'honest') =>
    CURVE.map((p, i) => `${i === 0 ? 'M' : 'L'}${xs[i].toFixed(1)},${yOf(p[key]).toFixed(1)}`).join(' ');

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Reported score versus columns searched">
      {/* the truth */}
      <line x1={L} y1={yOf(CHANCE)} x2={W - 10} y2={yOf(CHANCE)}
        stroke="var(--text-subtle)" strokeDasharray="4 4" strokeWidth={1.5} />
      <text x={W - 12} y={yOf(CHANCE) + 11} textAnchor="end" fontSize={9} fill="var(--text-muted)">
        chance — the truth
      </text>

      <path d={line('leaky')} fill="none" stroke="var(--accent-rose)" strokeWidth={2.5} />
      <path d={line('honest')} fill="none" stroke="var(--accent-emerald)" strokeWidth={2.5} />

      {CURVE.map((p, i) => (
        <g key={p.cols}>
          <circle cx={xs[i]} cy={yOf(p.leaky)} r={i === idx ? 4.5 : 2.4} fill="var(--accent-rose)" />
          <circle cx={xs[i]} cy={yOf(p.honest)} r={i === idx ? 4.5 : 2.4} fill="var(--accent-emerald)" />
          <text x={xs[i]} y={H - 6} textAnchor="middle" fontSize={8} fill="var(--text-muted)">{p.cols}</text>
        </g>
      ))}
      <line x1={xs[idx]} y1={8} x2={xs[idx]} y2={H - B + 2}
        stroke="var(--text-subtle)" strokeDasharray="3 3" strokeWidth={1} />
      <text x={L} y={10} fontSize={8.5} fill="var(--accent-rose)">consultant</text>
      <text x={L + 52} y={10} fontSize={8.5} fill="var(--accent-emerald)">honest</text>
    </svg>
  );
};

/* --------------------------------------------------------------- stage     */

export const LeakLab: React.FC<{
  solved: boolean;
  onSolved: () => void;
  onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [idx, setIdx] = useState(0);
  const p = CURVE[idx];
  const caught = p.leaky >= TARGET;

  useEffect(() => {
    if (caught && !solved) onSolved();
  }, [caught, solved, onSolved]);

  return (
    <div className="space-y-5">
      {/* the data */}
      <div className="rounded-3xl border border-agency-700 bg-agency-paper p-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="text-xs font-bold uppercase tracking-widest text-ink-muted">The evidence</div>
            <div className="font-mono text-lg font-extrabold text-ink-primary">
              {data.rows} customers × {data.cols.toLocaleString()} columns
            </div>
            <p className="mt-1 max-w-md text-xs leading-relaxed text-ink-secondary">
              Every value is a random number. The labels are coin flips. There is{' '}
              <b className="text-rose-400">no signal of any kind</b> in this data, so any process
              worth trusting must report about {CHANCE}%.
            </p>
          </div>
          <div className="rounded-2xl border border-agency-700 bg-agency-950 px-5 py-3 text-center">
            <div className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">Truth</div>
            <div className="font-mono text-3xl font-extrabold text-ink-secondary">{CHANCE}%</div>
          </div>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {/* the dial */}
        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
            <div className="mb-3">
              <div className="text-xs font-bold uppercase tracking-widest text-amber-400">
                Columns the consultant may search
              </div>
              <div className="font-mono text-3xl font-extrabold text-ink-primary">{p.cols.toLocaleString()}</div>
            </div>
            <input
              type="range"
              min={0}
              max={CURVE.length - 1}
              step={1}
              value={idx}
              onChange={(e) => setIdx(parseInt(e.target.value, 10))}
              className="vdy-range w-full"
              aria-label="Columns searched"
            />
            <div className="mt-1 flex justify-between text-[11px] font-semibold text-ink-muted">
              <span>← a few columns</span>
              <span>rummage through everything →</span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4 text-center">
              <div className="text-[10px] font-black uppercase tracking-wider text-rose-300">Consultant reports</div>
              <div className="font-mono text-4xl font-extrabold tabular-nums text-rose-300">{p.leaky}%</div>
              <div className="mt-1 text-[10px] text-rose-200/80">+{(p.leaky - CHANCE).toFixed(1)} above chance</div>
            </div>
            <div className="rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-center">
              <div className="text-[10px] font-black uppercase tracking-wider text-emerald-300">Honest process</div>
              <div className="font-mono text-4xl font-extrabold tabular-nums text-emerald-300">{p.honest}%</div>
              <div className="mt-1 text-[10px] text-emerald-200/80">
                {p.honest >= CHANCE ? '+' : ''}{(p.honest - CHANCE).toFixed(1)} above chance
              </div>
            </div>
          </div>
        </div>

        {/* the curve + explanation */}
        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-4">
            <LeakCurve idx={idx} />
          </div>
          <div className="rounded-2xl border border-agency-700 bg-agency-850 p-4 text-xs leading-relaxed text-ink-secondary">
            <b className="text-ink-primary">Where the leak is.</b> The consultant picks the 20
            best-looking columns using <b>all 60 rows</b> — including the rows they later test on.
            With enough columns, some are bound to correlate with the labels by pure chance, and
            that choice has already seen the answers. Cross-validation afterwards cannot undo it:
            the test rows were used to build the feature set.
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
              You just "proved" a {data.leaky.mean}% model on pure noise. 🚩
            </div>
            <p className="mx-auto mt-1 max-w-xl text-sm text-ink-secondary">
              That is the consultant's whole result — and you produced it from random numbers in one
              drag. The honest pipeline on the same data reports {data.honest.mean}%. The leak is not
              a rounding error; it invented {(data.leaky.mean - CHANCE).toFixed(1)} points of skill
              that do not exist.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">
              Continue →
            </GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: give the consultant enough columns to report{' '}
            <b className="text-rose-400">{TARGET}%+</b> on data with nothing in it.
          </div>
        )}
      </div>
    </div>
  );
};
