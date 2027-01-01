/**
 * PcaLab — the interactive heart of Case 62 (PCA / compression).
 *
 * Drag the component count and watch two real handwritten digits rebuild
 * themselves out of that many principal components. 64 pixels go in; the
 * question is how few numbers you can keep and still recognise the digit.
 *
 * Every pixel shown is a real PCA reconstruction of sklearn's digits dataset,
 * and the variance curve is the real explained_variance_ratio_, from
 * tools/export_ch13_labs.py. Regenerate with:
 *     python tools/export_ch13_labs.py
 */
import React, { useMemo, useState } from 'react';
import data from './data/case62.json';
import { GameButton } from './GameKit';

const KS = data.ks as number[];
const ORIGINALS = data.originals as number[][];
const DIGITS = data.digits as number[];
const RECON = data.recon as Record<string, number[][]>;
const ERRORS = data.errors as Record<string, number>;
const N85 = data.n85 as number;

const Digit: React.FC<{ px: number[]; label: string; caption?: string }> = ({ px, label, caption }) => {
  const max = 16;
  return (
    <div className="space-y-1 text-center">
      <div className="grid grid-cols-8 gap-0 overflow-hidden rounded-lg border border-agency-700"
        style={{ width: 96, height: 96 }}>
        {px.map((v, i) => {
          const t = Math.max(0, Math.min(1, v / max));
          return <div key={i} style={{ backgroundColor: `rgb(${Math.round(t * 251)},${Math.round(t * 191)},${Math.round(t * 36)})` }} />;
        })}
      </div>
      <div className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">{label}</div>
      {caption && <div className="text-[10px] text-ink-subtle">{caption}</div>}
    </div>
  );
};

const VarianceCurve: React.FC<{ k: number }> = ({ k }) => {
  const W = 340, H = 140, L = 32, B = 22;
  const cum = data.cumulative as number[];
  const n = cum.length;
  const xOf = (i: number) => L + ((i + 1) / n) * (W - L - 10);
  const yOf = (v: number) => H - B - v * (H - B - 16);
  const path = cum.map((v, i) => `${i === 0 ? 'M' : 'L'}${xOf(i).toFixed(1)},${yOf(v).toFixed(1)}`).join(' ');
  const idx = Math.min(k, n) - 1;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Cumulative explained variance">
      <line x1={L} y1={yOf(0.85)} x2={W - 10} y2={yOf(0.85)}
        stroke="var(--text-subtle)" strokeDasharray="4 4" strokeWidth={1} />
      <text x={W - 10} y={yOf(0.85) - 4} textAnchor="end" fontSize={8.5} fill="var(--text-subtle)">85%</text>
      <path d={path} fill="none" stroke="var(--accent-emerald)" strokeWidth={2.5} />
      <line x1={xOf(idx)} y1={10} x2={xOf(idx)} y2={H - B} stroke="var(--accent-amber)" strokeWidth={1.5} />
      <circle cx={xOf(idx)} cy={yOf(cum[idx])} r={4} fill="var(--accent-amber)" />
      <text x={xOf(idx)} y={yOf(cum[idx]) - 8} textAnchor="middle" fontSize={9} fontWeight={700} fill="var(--accent-amber)">
        {(cum[idx] * 100).toFixed(0)}%
      </text>
      {[1, 8, 16, 24, 32].map((t) => (
        <text key={t} x={xOf(t - 1)} y={H - 6} textAnchor="middle" fontSize={8.5} fill="var(--text-muted)">{t}</text>
      ))}
      <text x={L} y={14} fontSize={8.5} fill="var(--accent-emerald)">variance kept</text>
    </svg>
  );
};

export const PcaLab: React.FC<{
  solved: boolean; onSolved: () => void; onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [ki, setKi] = useState(0);
  const k = KS[ki];
  const recon = RECON[String(k)];
  const cum = (data.cumulative as number[])[Math.min(k, 32) - 1];
  const [seen, setSeen] = useState<Set<number>>(new Set([KS[0]]));

  const mark = (next: number) => {
    setKi(next);
    setSeen((s) => new Set(s).add(KS[next]));
  };

  // Gate: the point only lands if you have felt BOTH ends — the useless
  // low-k blur and the k where the digit comes back.
  const reachedUseful = useMemo(() => [...seen].some((v) => v >= 16), [seen]);
  const reachedBlur = useMemo(() => [...seen].some((v) => v <= 2), [seen]);
  React.useEffect(() => {
    if (reachedUseful && reachedBlur && !solved) onSolved();
  }, [reachedUseful, reachedBlur, solved, onSolved]);

  return (
    <div className="space-y-5">
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
          <div className="mb-4 flex items-end justify-between">
            <div>
              <div className="text-xs font-bold uppercase tracking-widest text-amber-400">Components kept</div>
              <div className="font-mono text-3xl font-extrabold text-ink-primary">
                {k} <span className="text-base font-normal text-ink-muted">of 64</span>
              </div>
            </div>
            <div className="text-right">
              <div className="text-[10px] uppercase tracking-wider text-ink-muted">pixel error</div>
              <div className="font-mono text-xl font-bold text-ink-secondary">{ERRORS[String(k)]}</div>
            </div>
          </div>

          <input type="range" min={0} max={KS.length - 1} step={1} value={ki}
            onChange={(e) => mark(Number(e.target.value))}
            className="vdy-range w-full" aria-label="Number of principal components" />
          <div className="mt-1 flex justify-between text-[10px] font-mono text-ink-subtle">
            {KS.map((v) => <span key={v}>{v}</span>)}
          </div>

          <div className="mt-5 flex flex-wrap items-start justify-center gap-x-6 gap-y-4">
            {[0, 1].map((d) => (
              <div key={d} className="flex items-center gap-3">
                <Digit px={ORIGINALS[d]} label="original" caption={`a ${DIGITS[d]}`} />
                <span className="text-ink-subtle">→</span>
                <Digit px={recon[d]} label={`${k} comp`} caption={k === 64 ? 'exact' : ''} />
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
            <VarianceCurve k={k} />
            <p className="mt-1 text-[11px] leading-relaxed text-ink-muted">
              Keeping {k} of 64 components preserves <b className="text-ink-secondary">{(cum * 100).toFixed(1)}%</b>{' '}
              of the variance. The first component alone carries{' '}
              {((data.ratios as number[])[0] * 100).toFixed(1)}% — the curve is steep at the start,
              which is the only reason compression works at all.
            </p>
          </div>

          <div className="rounded-2xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-xs leading-relaxed text-emerald-200">
            <b>{N85} components</b> reach 85% of the variance, and <b>{data.n95}</b> reach 95%.
            So {N85} numbers stand in for 64 — a {(100 - (N85 / 64) * 100).toFixed(0)}% cut — and the
            digits are still plainly readable. PCA does not pick the <i>best pixels</i>; it builds new
            axes along the directions the data actually varies in, and throws away the rest.
          </div>

          <div className="grid grid-cols-2 gap-2 text-[11px]">
            <div className={`rounded-xl border p-3 ${reachedBlur ? 'border-emerald-500/50 bg-emerald-500/10 text-emerald-300' : 'border-agency-700 bg-agency-850 text-ink-muted'}`}>
              {reachedBlur ? '✓' : '○'} See it break (1–2 components)
            </div>
            <div className={`rounded-xl border p-3 ${reachedUseful ? 'border-emerald-500/50 bg-emerald-500/10 text-emerald-300' : 'border-agency-700 bg-agency-850 text-ink-muted'}`}>
              {reachedUseful ? '✓' : '○'} See it come back (16+)
            </div>
          </div>
        </div>
      </div>

      <div className={`rounded-3xl border p-5 text-center transition-all ${
        solved ? 'vdy-pop border-emerald-500/50 bg-emerald-500/10' : 'border-agency-700 bg-agency-850'}`}>
        {solved ? (
          <>
            <div className="text-lg font-extrabold text-emerald-400">You found the knee. 🗜️</div>
            <p className="mx-auto mt-1 max-w-xl text-sm text-ink-secondary">
              At 1 component both digits are the same grey smudge (error {ERRORS['1']}). By 16 they
              are unmistakable (error {ERRORS['16']}) on a quarter of the numbers. Information is not
              the same thing as data.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">Continue →</GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: drag all the way down, then all the way up — find where the digit dies and where it returns.
          </div>
        )}
      </div>
    </div>
  );
};
