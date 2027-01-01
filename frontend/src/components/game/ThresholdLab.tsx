/**
 * ThresholdLab — the interactive heart of Case 54 (classification).
 *
 * A hand-crafted, deterministic set of "patients", each with a model score
 * (predicted probability of malignant) and a true label. The player drags the
 * decision threshold and watches, live:
 *   - every patient dot jump between TP / FN / FP / TN,
 *   - the confusion matrix counts update,
 *   - precision & recall bars animate,
 *   - a "missed cancers" danger meter.
 *
 * The teaching goal (and the stage gate): lower the threshold until recall hits
 * 100% — catch EVERY cancer — and feel precision fall as the price. Pure
 * client-side; no backend needed. The numbers mirror the story's 10%-prevalence
 * screening puzzle.
 */
import React, { useMemo, useState } from 'react';
import { MetricBar, GameButton } from './GameKit';

interface Patient { id: number; p: number; malignant: boolean; }

/** Deterministic shuffle so the ward looks like real, mixed patients rather
 *  than a sorted block of tumours — and looks identical on every visit. */
function seededShuffle<T>(arr: T[], seed: number): T[] {
  const out = [...arr];
  let s = seed;
  for (let i = out.length - 1; i > 0; i--) {
    s = (s * 1664525 + 1013904223) % 4294967296;
    const j = s % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

// 8 cancers (incl. one sneaky low-score miss at 0.23) + 30 benign with overlap.
const ROSTER: Patient[] = [
  // malignant (label 1)
  { id: 1, p: 0.92, malignant: true },
  { id: 2, p: 0.88, malignant: true },
  { id: 3, p: 0.81, malignant: true },
  { id: 4, p: 0.77, malignant: true },
  { id: 5, p: 0.66, malignant: true },
  { id: 6, p: 0.58, malignant: true },
  { id: 7, p: 0.41, malignant: true },
  { id: 8, p: 0.23, malignant: true }, // the dangerous, easily-missed tumour
  // benign (label 0)
  ...[0.02, 0.05, 0.07, 0.09, 0.11, 0.12, 0.14, 0.15, 0.17, 0.18,
      0.19, 0.21, 0.22, 0.24, 0.26, 0.27, 0.28, 0.29, 0.31, 0.33,
      0.35, 0.37, 0.39, 0.42, 0.44, 0.46, 0.48, 0.51, 0.09, 0.13,
     ].map((p, i) => ({ id: 100 + i, p, malignant: false })),
];

const PATIENTS: Patient[] = seededShuffle(ROSTER, 20260114);

type Outcome = 'tp' | 'fn' | 'fp' | 'tn';

const OUTCOME_STYLE: Record<Outcome, { dot: string; ring: string; label: string }> = {
  tp: { dot: 'bg-emerald-500', ring: 'ring-emerald-400/40', label: 'Cancer caught' },
  fn: { dot: 'bg-rose-500', ring: 'ring-rose-400/60', label: 'Cancer MISSED' },
  fp: { dot: 'bg-amber-400', ring: 'ring-amber-300/40', label: 'False alarm' },
  tn: { dot: 'bg-agency-600', ring: 'ring-transparent', label: 'Healthy, cleared' },
};

function classify(p: Patient, thr: number): Outcome {
  const predPos = p.p >= thr;
  if (p.malignant) return predPos ? 'tp' : 'fn';
  return predPos ? 'fp' : 'tn';
}

export const ThresholdLab: React.FC<{
  solved: boolean;
  onSolved: () => void;
  onContinue: () => void;
}> = ({ solved, onSolved, onContinue }) => {
  const [thr, setThr] = useState(0.5);

  const counts = useMemo(() => {
    const c = { tp: 0, fn: 0, fp: 0, tn: 0 } as Record<Outcome, number>;
    for (const pt of PATIENTS) c[classify(pt, thr)]++;
    return c;
  }, [thr]);

  const { tp, fn, fp, tn } = counts;
  const recall = tp + fn === 0 ? 0 : (tp / (tp + fn)) * 100;
  const precision = tp + fp === 0 ? 0 : (tp / (tp + fp)) * 100;
  const caughtAll = fn === 0;

  // Fire the gate the first time every cancer is caught.
  React.useEffect(() => {
    if (caughtAll && !solved) onSolved();
  }, [caughtAll, solved, onSolved]);

  return (
    <div className="space-y-5">
      {/* Danger meter + the slider */}
      <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5 shadow-lg">
        <div className="mb-4 flex items-center justify-between gap-3">
          <div>
            <div className="text-xs font-bold uppercase tracking-widest text-amber-400">Decision threshold</div>
            <div className="font-mono text-3xl font-extrabold text-ink-primary tabular-nums">
              {thr.toFixed(2)}
            </div>
          </div>
          <div
            className={`rounded-2xl border px-4 py-2 text-center transition-colors ${
              fn === 0
                ? 'border-emerald-500/50 bg-emerald-500/10'
                : 'border-rose-500/50 bg-rose-500/10'
            }`}
          >
            <div className="text-[10px] font-bold uppercase tracking-wider text-ink-muted">Cancers missed</div>
            <div className={`font-mono text-2xl font-extrabold tabular-nums ${fn === 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
              {fn}
            </div>
          </div>
        </div>

        <input
          type="range"
          min={0.05}
          max={0.95}
          step={0.01}
          value={thr}
          onChange={(e) => setThr(parseFloat(e.target.value))}
          className="vdy-range w-full"
          aria-label="Decision threshold"
        />
        <div className="mt-1 flex justify-between text-[11px] font-semibold text-ink-muted">
          <span>← catch everything (more false alarms)</span>
          <span>be strict (miss cancers) →</span>
        </div>
      </div>

      {/* Patient dot grid */}
      <div className="rounded-3xl border border-agency-700 bg-agency-paper p-5">
        <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] font-semibold">
          {(['tp', 'fn', 'fp', 'tn'] as Outcome[]).map((o) => (
            <span key={o} className="inline-flex items-center gap-1.5 text-ink-secondary">
              <span className={`inline-block h-3 w-3 rounded-full ${OUTCOME_STYLE[o].dot}`} />
              {OUTCOME_STYLE[o].label}
            </span>
          ))}
        </div>
        <div className="grid grid-cols-8 gap-2 sm:grid-cols-10 lg:grid-cols-[repeat(13,minmax(0,1fr))]">
          {PATIENTS.map((pt) => {
            const o = classify(pt, thr);
            const s = OUTCOME_STYLE[o];
            return (
              <div
                key={pt.id}
                title={`${pt.malignant ? 'Malignant' : 'Benign'} · score ${pt.p.toFixed(2)} → ${s.label}`}
                className={`vdy-dot-move grid aspect-square place-items-center rounded-lg ring-2 ${s.dot} ${s.ring} ${
                  o === 'fn' ? 'vdy-glow' : ''
                }`}
                style={o === 'fn' ? ({ ['--vdy-glow' as any]: 'rgba(244,63,94,0.6)' }) : undefined}
              >
                {pt.malignant && <span className="text-[10px] font-black text-white/90">✚</span>}
              </div>
            );
          })}
        </div>
        <p className="mt-3 text-[11px] text-ink-muted">
          Each tile is a patient; ✚ marks a true tumour. Drag the threshold and watch tiles flip.
        </p>
      </div>

      {/* Confusion matrix + metrics */}
      <div className="grid gap-4 md:grid-cols-2">
        <div className="rounded-3xl border border-agency-700 bg-agency-900 p-5">
          <div className="mb-3 text-xs font-bold uppercase tracking-widest text-ink-secondary">Confusion matrix</div>
          <div className="grid grid-cols-2 gap-2">
            <Cell n={tp} label="True positive" sub="caught cancer" tone="emerald" />
            <Cell n={fn} label="False negative" sub="missed cancer" tone="rose" danger={fn > 0} />
            <Cell n={fp} label="False positive" sub="false alarm" tone="amber" />
            <Cell n={tn} label="True negative" sub="cleared healthy" tone="slate" />
          </div>
        </div>

        <div className="flex flex-col justify-center gap-4 rounded-3xl border border-agency-700 bg-agency-900 p-5">
          <MetricBar label="Recall (cancers caught)" value={recall} tone={recall >= 100 ? 'emerald' : 'rose'} />
          <MetricBar label="Precision (alarms that were real)" value={precision} tone="amber" />
          <p className="text-[11px] leading-relaxed text-ink-muted">
            Recall is what a screening test lives or dies by — a missed cancer is far worse than a
            false alarm. But chase recall too hard and precision collapses into noise.
          </p>
        </div>
      </div>

      {/* Gate */}
      <div
        className={`rounded-3xl border p-5 text-center transition-all ${
          caughtAll ? 'vdy-pop border-emerald-500/50 bg-emerald-500/10' : 'border-agency-700 bg-agency-850'
        }`}
      >
        {caughtAll ? (
          <>
            <div className="text-lg font-extrabold text-emerald-400">100% recall — every cancer caught. 🎯</div>
            <p className="mx-auto mt-1 max-w-md text-sm text-ink-secondary">
              Notice the price: precision dropped to <b>{Math.round(precision)}%</b>. That is the
              trade-off at the centre of classification. You felt it, now you own it.
            </p>
            <GameButton onClick={onContinue} tone="emerald" size="lg" className="mt-4">
              Continue →
            </GameButton>
          </>
        ) : (
          <div className="text-sm font-semibold text-ink-secondary">
            🎯 Mission: drag the threshold until <b className="text-amber-400">0 cancers are missed</b> to unlock the next stage.
          </div>
        )}
      </div>
    </div>
  );
};

const Cell: React.FC<{ n: number; label: string; sub: string; tone: 'emerald' | 'rose' | 'amber' | 'slate'; danger?: boolean }> = ({
  n, label, sub, tone, danger,
}) => {
  const tones = {
    emerald: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-400',
    rose: 'border-rose-500/40 bg-rose-500/10 text-rose-400',
    amber: 'border-amber-500/40 bg-amber-500/10 text-amber-400',
    slate: 'border-agency-700 bg-agency-850 text-ink-muted',
  }[tone];
  return (
    <div className={`rounded-2xl border p-3 ${tones} ${danger ? 'vdy-glow' : ''}`} style={danger ? ({ ['--vdy-glow' as any]: 'rgba(244,63,94,0.5)' }) : undefined}>
      <div className="font-mono text-3xl font-extrabold tabular-nums">{n}</div>
      <div className="text-xs font-bold">{label}</div>
      <div className="text-[10px] opacity-80">{sub}</div>
    </div>
  );
};
