/**
 * CostLab — the interactive heart of Case 58 (when accuracy lies).
 *
 * Fraud is 4% of payments. A missed fraud costs the bank £500; a wrongly blocked
 * card costs £20. The player drags the decision threshold and watches the BILL,
 * not the accuracy — and discovers the cheapest threshold is nowhere near 0.5,
 * and that the most accurate model is not the cheapest one.
 *
 * Distinct from Case 54's Threshold Lab: there the axis was precision vs recall,
 * here it is money, and there is a genuine optimum to find.
 *
 * Real measurements on the case's own data (make_classification 5000 rows,
 * 4% positive, seed 3) from tools/export_ch12_labs.py. Regenerate with:
 *     python tools/export_ch12_labs.py
 */
import React, { useEffect, useState } from 'react';
import data from './data/case58.json';
import { GameButton } from './GameKit';

type Row = { thr: number; cost: number; acc: number; recall: number; fn: number; fp: number };
const CURVE = data.curve as Row[];
const BEST = data.best as Row;
const BASE = data.baseline as Row;
const MAX_COST = Math.max(...CURVE.map((r) => r.cost), BASE.cost);
const gbp = (n: number) => `£${n.toLocaleString()}`;

const CostCurve: React.FC<{ idx: number }> = ({ idx }) => {
  const W = 340, H = 150, L = 34, B = 26;
  const xs = CURVE.map((_, i) => L + (i * (W - L - 12)) / (CURVE.length - 1));
  const yOf = (v: number) => H - B - (v / MAX_COST) * (H - B - 16);
  const line = CURVE.map((r, i) => `${i === 0 ? 'M' : 'L'}${xs[i].toFixed(1)},${yOf(r.cost).toFixed(1)}`).join(' ');
  const bestI = CURVE.findIndex((r) => r.thr === BEST.thr);

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Total cost by decision threshold">
      <path d={line} fill="none" stroke="var(--accent-amber)" strokeWidth={2.5} />
      <circle cx={xs[bestI]} cy={yOf(BEST.cost)} r={5} fill="var(--accent-emerald)" />
      <text x={xs[bestI]} y={yOf(BEST.cost) - 9} textAnchor="middle" fontSize={8.5} fill="var(--accent-emerald)">
        cheapest
      </text>
      <circle cx={xs[idx]} cy={yOf(CURVE[idx].cost)} r={4.5} fill="var(--text-primary)" />
      <line x1={xs[idx]} y1={10} x2={xs[idx]} y2={H - B + 2}
        stroke="var(--text-subtle)" strokeDasharray="3 3" strokeWidth={1} />
      {CURVE.map((r, i) =>
        i % 3 === 0 ? (
          <text key={r.thr} x={xs[i]} y={H - 8} textAnchor="middle" fontSize={8} fill="var(--text-muted)">
            {r.thr.toFixed(2)}
          </text>
        ) : null
      )}
      <text x={L - 4} y={14} textAnchor="end" fontSize={8} fill="var(--text-muted)">£</text>
      <text x={W / 2} y={12} textAnchor="middle" fontSize={8.5} fill="var(--accent-amber)">
        total cost to the bank
      </text>
    </svg>
  );
};

export const CostLab: React.FC<{
  solved: boolean;
  onSolved: () => void;
  onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [idx, setIdx] = useState(CURVE.findIndex((r) => Math.abs(r.thr - 0.5) < 0.001));
  const r = CURVE[idx];
  const atBest = r.cost <= BEST.cost;

  useEffect(() => {
    if (atBest && !solved) onSolved();
  }, [atBest, solved, onSolved]);

  return (
    <div className="space-y-5">
      {/* the brief */}
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-2xl border border-agency-700 bg-agency-paper p-4">
          <div className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">The payments</div>
          <div className="font-mono text-xl font-extrabold text-ink-primary">
            {data.testRows.toLocaleString()} cards
          </div>
          <div className="text-[11px] text-ink-secondary">{data.frauds} of them fraudulent</div>
        </div>
        <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-4">
          <div className="text-[10px] font-bold uppercase tracking-wider text-rose-300">Missed fraud</div>
          <div className="font-mono text-xl font-extrabold text-rose-300">{gbp(data.missCost)}</div>
          <div className="text-[11px] text-rose-200/80">each</div>
        </div>
        <div className="rounded-2xl border border-amber-500/40 bg-amber-500/10 p-4">
          <div className="text-[10px] font-bold uppercase tracking-wider text-amber-300">Blocked good card</div>
          <div className="font-mono text-xl font-extrabold text-amber-300">{gbp(data.blockCost)}</div>
          <div className="text-[11px] text-amber-200/80">each</div>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
            <div className="mb-3 flex items-end justify-between">
              <div>
                <div className="text-xs font-bold uppercase tracking-widest text-amber-400">Block if risk above</div>
                <div className="font-mono text-3xl font-extrabold text-ink-primary">{r.thr.toFixed(2)}</div>
              </div>
              <div className="text-right">
                <div className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">The bill</div>
                <div className={`font-mono text-3xl font-extrabold ${atBest ? 'text-emerald-400' : 'text-amber-300'}`}>
                  {gbp(r.cost)}
                </div>
              </div>
            </div>
            <input
              type="range"
              min={0}
              max={CURVE.length - 1}
              step={1}
              value={idx}
              onChange={(e) => setIdx(parseInt(e.target.value, 10))}
              className="vdy-range w-full"
              aria-label="Decision threshold"
            />
            <div className="mt-1 flex justify-between text-[11px] font-semibold text-ink-muted">
              <span>← block freely (annoy customers)</span>
              <span>let it through (miss fraud) →</span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 p-3 text-center">
              <div className="text-[10px] font-black uppercase tracking-wider text-rose-300">Fraud missed</div>
              <div className="font-mono text-2xl font-extrabold text-rose-300">{r.fn}</div>
              <div className="text-[10px] text-rose-200/80">{gbp(r.fn * data.missCost)}</div>
            </div>
            <div className="rounded-2xl border border-amber-500/40 bg-amber-500/10 p-3 text-center">
              <div className="text-[10px] font-black uppercase tracking-wider text-amber-300">Cards blocked</div>
              <div className="font-mono text-2xl font-extrabold text-amber-300">{r.fp}</div>
              <div className="text-[10px] text-amber-200/80">{gbp(r.fp * data.blockCost)}</div>
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-4">
            <CostCurve idx={idx} />
          </div>

          {/* accuracy, deliberately demoted to a footnote */}
          <div className="rounded-2xl border border-agency-700 bg-agency-850 p-4">
            <div className="flex items-center justify-between text-sm">
              <span className="font-bold text-ink-secondary">Accuracy at this threshold</span>
              <span className="font-mono text-xl font-extrabold text-ink-muted">{r.acc}%</span>
            </div>
            <p className="mt-2 text-[11px] leading-relaxed text-ink-muted">
              Watch this number while you drag. It barely moves, it does not point at the cheapest
              setting, and blocking nothing at all scores {BASE.acc}% while costing{' '}
              {gbp(BASE.cost)}. Accuracy is not the bank's problem.
            </p>
          </div>
        </div>
      </div>

      <div
        className={`rounded-3xl border p-5 text-center transition-all ${
          solved ? 'vdy-pop border-emerald-500/50 bg-emerald-500/10' : 'border-agency-700 bg-agency-850'
        }`}
      >
        {solved ? (
          <>
            <div className="text-lg font-extrabold text-emerald-400">
              Cheapest threshold: {BEST.thr.toFixed(2)} — {gbp(BEST.cost)}. 💷
            </div>
            <p className="mx-auto mt-1 max-w-xl text-sm text-ink-secondary">
              Not 0.50, and not the most accurate setting either. Saying no to everything is{' '}
              {BASE.acc}% accurate and costs {gbp(BASE.cost)} — {gbp(BASE.cost - BEST.cost)} more.
              The threshold is a business decision, and the exchange rate is {gbp(data.missCost)} to{' '}
              {gbp(data.blockCost)}.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">
              Continue →
            </GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: find the threshold that costs the bank the least. Ignore accuracy entirely.
          </div>
        )}
      </div>
    </div>
  );
};
