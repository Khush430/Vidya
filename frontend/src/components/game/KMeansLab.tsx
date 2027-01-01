/**
 * KMeansLab — the interactive heart of Case 60 (k-means by hand).
 *
 * Step through Lloyd's algorithm one half-move at a time and watch it converge:
 * assign every point to its nearest centroid, move each centroid to the mean of
 * its points, repeat. The same algorithm the mission implements by hand.
 *
 * Two runs are included, from two real random starts. One finds the good answer
 * (inertia 203.7); the other gets stuck in a local optimum (792.3) — 4 of the 12
 * seeds tried did. Toggling between them is the whole argument for n_init and
 * k-means++ in one click.
 *
 * All frames, centroids and inertias are real output of Lloyd's algorithm on the
 * case's own make_blobs(300, centers=3, cluster_std=0.6, random_state=4), from
 * tools/export_ch13_labs.py. Regenerate with:
 *     python tools/export_ch13_labs.py
 */
import React, { useEffect, useRef, useState } from 'react';
import data from './data/case60.json';
import { GameButton } from './GameKit';

type Frame = { centroids: number[][]; labels: number[]; inertia: number };
const PTS = data.points as number[][];
const GOOD = data.frames as Frame[];
const BAD = data.framesBad as Frame[];
const CLUSTER_COLORS = ['#34d399', '#c084fc', '#fbbf24'];

const xs = PTS.map((p) => p[0]);
const ys = PTS.map((p) => p[1]);
const PAD = 1;
const X0 = Math.min(...xs) - PAD, X1 = Math.max(...xs) + PAD;
const Y0 = Math.min(...ys) - PAD, Y1 = Math.max(...ys) + PAD;

const Scatter: React.FC<{ frame: Frame; showAssign: boolean }> = ({ frame, showAssign }) => {
  const ref = useRef<HTMLCanvasElement | null>(null);
  useEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext('2d');
    if (!ctx) return;
    const W = cv.width;
    ctx.clearRect(0, 0, W, W);
    const px = (x: number) => ((x - X0) / (X1 - X0)) * W;
    const py = (y: number) => W - ((y - Y0) / (Y1 - Y0)) * W;

    PTS.forEach((p, i) => {
      ctx.beginPath();
      ctx.arc(px(p[0]), py(p[1]), 2.8, 0, Math.PI * 2);
      ctx.fillStyle = showAssign ? CLUSTER_COLORS[frame.labels[i]] : '#64748b';
      ctx.fill();
    });

    frame.centroids.forEach((c, j) => {
      const x = px(c[0]), y = py(c[1]);
      ctx.strokeStyle = CLUSTER_COLORS[j];
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(x - 9, y - 9); ctx.lineTo(x + 9, y + 9);
      ctx.moveTo(x + 9, y - 9); ctx.lineTo(x - 9, y + 9);
      ctx.stroke();
      ctx.strokeStyle = '#0b1220';
      ctx.lineWidth = 1.2;
      ctx.stroke();
    });
  }, [frame, showAssign]);

  return <canvas ref={ref} width={420} height={420}
    className="aspect-square w-full rounded-2xl border border-agency-700 bg-agency-950" />;
};

const ElbowChart: React.FC<{ k: number | null }> = ({ k }) => {
  const W = 300, H = 130, L = 30, B = 24;
  const ks = data.ks as number[];
  const vals = data.elbow as number[];
  const xsC = ks.map((_, i) => L + (i * (W - L - 12)) / (ks.length - 1));
  const max = Math.max(...vals);
  const yOf = (v: number) => H - B - (v / max) * (H - B - 14);
  const path = vals.map((v, i) => `${i === 0 ? 'M' : 'L'}${xsC[i].toFixed(1)},${yOf(v).toFixed(1)}`).join(' ');
  const ki = k ? ks.indexOf(k) : -1;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Inertia by number of clusters">
      <path d={path} fill="none" stroke="var(--accent-amber)" strokeWidth={2.5} />
      {ks.map((kk, i) => (
        <g key={kk}>
          <circle cx={xsC[i]} cy={yOf(vals[i])} r={kk === 3 ? 5 : 2.5}
            fill={kk === 3 ? 'var(--accent-emerald)' : 'var(--accent-amber)'} />
          <text x={xsC[i]} y={H - 7} textAnchor="middle" fontSize={8.5} fill="var(--text-muted)">{kk}</text>
        </g>
      ))}
      {ki >= 0 && <line x1={xsC[ki]} y1={8} x2={xsC[ki]} y2={H - B + 2}
        stroke="var(--text-subtle)" strokeDasharray="3 3" strokeWidth={1} />}
      <text x={L} y={12} fontSize={8.5} fill="var(--accent-amber)">inertia</text>
      <text x={xsC[2]} y={yOf(vals[2]) - 10} textAnchor="middle" fontSize={8.5} fill="var(--accent-emerald)">
        the elbow
      </text>
    </svg>
  );
};

export const KMeansLab: React.FC<{
  solved: boolean; onSolved: () => void; onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [lucky, setLucky] = useState(true);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const run = lucky ? GOOD : BAD;
  const i = Math.min(step, run.length - 1);
  const frame = run[i];
  const done = i === run.length - 1;

  useEffect(() => {
    if (!playing) return;
    if (done) { setPlaying(false); return; }
    const t = setTimeout(() => setStep((s) => s + 1), 750);
    return () => clearTimeout(t);
  }, [playing, done, i]);

  useEffect(() => {
    if (done && lucky && !solved) onSolved();
  }, [done, lucky, solved, onSolved]);

  return (
    <div className="space-y-5">
      <div className="grid gap-4 lg:grid-cols-[420px_1fr]">
        <div className="space-y-2">
          <Scatter frame={frame} showAssign />
          <p className="text-[11px] text-ink-muted">
            300 incident locations. ✕ marks each patrol base; colours show which base
            each incident is currently assigned to.
          </p>
        </div>

        <div className="space-y-4">
          <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
            <div className="mb-3 flex items-end justify-between">
              <div>
                <div className="text-xs font-bold uppercase tracking-widest text-amber-400">
                  Iteration {i} of {run.length - 1}
                </div>
                <div className="font-mono text-2xl font-extrabold text-ink-primary">
                  inertia {frame.inertia}
                </div>
              </div>
              <div className={`rounded-xl border px-3 py-1 text-[11px] font-black ${
                done ? 'border-emerald-500/50 bg-emerald-500/10 text-emerald-300'
                     : 'border-agency-700 bg-agency-850 text-ink-muted'}`}>
                {done ? 'CONVERGED' : 'MOVING'}
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              <GameButton tone="slate" onClick={() => setStep((s) => Math.max(0, s - 1))}>◀ Back</GameButton>
              <GameButton onClick={() => setStep((s) => Math.min(run.length - 1, s + 1))} disabled={done}>
                Step ▶
              </GameButton>
              <GameButton tone="emerald" onClick={() => { setStep(0); setPlaying(true); }}>▶ Play</GameButton>
              <GameButton tone="slate" onClick={() => { setStep(0); setPlaying(false); }}>Reset</GameButton>
            </div>

            <button
              onClick={() => { setLucky((v) => !v); setStep(0); setPlaying(false); }}
              className={`mt-4 w-full rounded-xl border-2 py-2 text-xs font-extrabold transition-all ${
                lucky ? 'border-agency-700 bg-agency-850 text-ink-secondary hover:border-rose-400/60'
                      : 'border-rose-400 bg-rose-500/15 text-rose-300'}`}
            >
              🎲 {lucky ? 'Try an unlucky random start' : 'Back to the lucky start'}
            </button>
          </div>

          <div className={`rounded-2xl border p-4 text-xs leading-relaxed ${
            lucky ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
                  : 'border-rose-500/40 bg-rose-500/10 text-rose-200'}`}>
            {lucky ? (
              <>Two steps per iteration: <b>assign</b> each point to its nearest base, then{' '}
              <b>move</b> each base to the mean of its points. Inertia — the total squared distance —
              falls every single iteration and never rises. That is the guarantee k-means gives you.</>
            ) : (
              <>Same algorithm, same data, different random start: it settles at inertia{' '}
              <b>{BAD[BAD.length - 1].inertia}</b> instead of <b>{GOOD[GOOD.length - 1].inertia}</b>,
              splitting one real cluster and merging two others. {data.stuckOutOf12} of the 12 starts
              tried ended here. k-means finds <i>a</i> local optimum, not <i>the</i> answer — which is
              why sklearn runs it 10 times over and keeps the best.</>
            )}
          </div>

          <div className="rounded-2xl border border-agency-700 bg-agency-900 p-4">
            <ElbowChart k={3} />
            <p className="mt-1 text-[11px] leading-relaxed text-ink-muted">
              Nobody tells you k. Inertia always falls as k rises, so the lowest score is never the
              answer — you look for the bend. Here it drops {(data.elbow[1] - data.elbow[2]).toFixed(0)}{' '}
              going to k=3, then only {(data.elbow[2] - data.elbow[3]).toFixed(0)} going to k=4.
            </p>
          </div>
        </div>
      </div>

      <div className={`rounded-3xl border p-5 text-center transition-all ${
        solved ? 'vdy-pop border-emerald-500/50 bg-emerald-500/10' : 'border-agency-700 bg-agency-850'}`}>
        {solved ? (
          <>
            <div className="text-lg font-extrabold text-emerald-400">
              Converged at inertia {GOOD[GOOD.length - 1].inertia}. 📍
            </div>
            <p className="mx-auto mt-1 max-w-xl text-sm text-ink-secondary">
              No answer key, no labels — and it recovered the three real groups exactly
              (ARI {data.ari} against the truth). Two rules, repeated until nothing moves.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">Continue →</GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: run the lucky start to convergence — step until the bases stop moving.
          </div>
        )}
      </div>
    </div>
  );
};
