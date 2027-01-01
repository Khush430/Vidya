/**
 * GameKit — small, dependency-free game primitives for Play mode.
 * Confetti, XP bursts, a reacting detective mascot, a typewriter, animated
 * bars and a confusion-matrix dot grid. Everything respects reduced motion
 * through the `.reduce-motion` class set on the Play root.
 */
import React, { useEffect, useRef, useState } from 'react';

/* ----------------------------------------------------------- Confetti burst */

const CONFETTI_COLORS = ['#f59e0b', '#10b981', '#a855f7', '#3b82f6', '#fb7185', '#fbbf24'];

export const Confetti: React.FC<{ fire: number; pieces?: number }> = ({ fire, pieces = 90 }) => {
  const [burst, setBurst] = useState<number[]>([]);
  useEffect(() => {
    if (fire > 0) {
      setBurst(Array.from({ length: pieces }, (_, i) => i));
      const t = setTimeout(() => setBurst([]), 1700);
      return () => clearTimeout(t);
    }
  }, [fire, pieces]);

  if (burst.length === 0) return null;
  return (
    <div className="pointer-events-none fixed inset-0 z-50 overflow-hidden" aria-hidden="true">
      {burst.map((i) => {
        const left = Math.random() * 100;
        const tx = (Math.random() - 0.5) * 340;
        const ty = 260 + Math.random() * 520;
        const rot = 360 + Math.random() * 720;
        const delay = Math.random() * 0.25;
        const color = CONFETTI_COLORS[i % CONFETTI_COLORS.length];
        return (
          <span
            key={i}
            className="vdy-confetti-piece"
            style={{
              left: `${left}%`,
              background: color,
              // @ts-ignore custom props
              '--tx': `${tx}px`,
              '--ty': `${ty}px`,
              '--rot': `${rot}deg`,
              '--delay': `${delay}s`,
            } as React.CSSProperties}
          />
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------- XP fly chip  */

export const XpBurst: React.FC<{ amount: number; trigger: number }> = ({ amount, trigger }) => {
  const [show, setShow] = useState(false);
  useEffect(() => {
    if (trigger > 0) {
      setShow(true);
      const t = setTimeout(() => setShow(false), 1100);
      return () => clearTimeout(t);
    }
  }, [trigger]);
  if (!show) return null;
  return (
    <span className="vdy-xp-chip pointer-events-none absolute left-1/2 -translate-x-1/2 -top-2 z-20 whitespace-nowrap rounded-full bg-amber-400 px-3 py-1 text-sm font-extrabold text-slate-950 shadow-lg">
      +{amount} XP
    </span>
  );
};

/* ------------------------------------------------------------- Mascot       */

export type Mood = 'idle' | 'happy' | 'thinking' | 'alert' | 'proud';

const MOOD_STYLE: Record<Mood, { ring: string; glow: string; emoji: string; face: string }> = {
  idle:     { ring: 'border-amber-400/70',   glow: 'rgba(245,158,11,0.5)',  emoji: '🕵️', face: 'on the case' },
  thinking: { ring: 'border-blue-400/70',    glow: 'rgba(59,130,246,0.5)',  emoji: '🧐', face: 'hmm…' },
  happy:    { ring: 'border-emerald-400/70', glow: 'rgba(16,185,129,0.5)',  emoji: '😎', face: 'nice!' },
  alert:    { ring: 'border-rose-400/70',    glow: 'rgba(244,63,94,0.5)',   emoji: '😲', face: 'careful!' },
  proud:    { ring: 'border-purple-400/70',  glow: 'rgba(168,85,247,0.55)', emoji: '🤩', face: 'legend' },
};

export const Mascot: React.FC<{ mood?: Mood; say?: string; size?: 'sm' | 'lg' }> = ({
  mood = 'idle',
  say,
  size = 'lg',
}) => {
  const m = MOOD_STYLE[mood];
  const dim = size === 'lg' ? 'w-16 h-16 text-3xl' : 'w-11 h-11 text-xl';
  return (
    <div className="flex items-center gap-3">
      <div
        className={`vdy-float vdy-glow grid place-items-center rounded-2xl border-2 bg-agency-850 ${m.ring} ${dim}`}
        style={{ ['--vdy-glow' as any]: m.glow }}
      >
        <span className="vdy-blink select-none">{m.emoji}</span>
      </div>
      {say && (
        <div className="relative max-w-xs rounded-2xl rounded-bl-sm border border-agency-700 bg-agency-900 px-3.5 py-2 text-sm text-ink-secondary shadow-md">
          {say}
        </div>
      )}
    </div>
  );
};

/* ------------------------------------------------------------- Typewriter   */

export const Typewriter: React.FC<{ text: string; speed?: number; className?: string; onDone?: () => void }> = ({
  text,
  speed = 18,
  className,
  onDone,
}) => {
  const reduce = typeof document !== 'undefined' && document.documentElement.classList.contains('reduce-motion');
  const [out, setOut] = useState(reduce ? text : '');
  const doneRef = useRef(false);
  useEffect(() => {
    if (reduce) {
      if (!doneRef.current) { doneRef.current = true; onDone?.(); }
      setOut(text);
      return;
    }
    setOut('');
    doneRef.current = false;
    let i = 0;
    const id = setInterval(() => {
      i++;
      setOut(text.slice(0, i));
      if (i >= text.length) {
        clearInterval(id);
        if (!doneRef.current) { doneRef.current = true; onDone?.(); }
      }
    }, speed);
    return () => clearInterval(id);
  }, [text, speed]); // eslint-disable-line
  return <span className={className}>{out}</span>;
};

/* ------------------------------------------------------------- Stage progress */

export const StageProgress: React.FC<{ labels: string[]; active: number }> = ({ labels, active }) => (
  <div className="flex items-center gap-1.5 sm:gap-2">
    {labels.map((label, i) => {
      const done = i < active;
      const now = i === active;
      return (
        <React.Fragment key={label}>
          <div className="flex items-center gap-2">
            <div
              className={`grid h-7 w-7 place-items-center rounded-full text-xs font-bold transition-all ${
                done
                  ? 'bg-emerald-500 text-white'
                  : now
                  ? 'bg-amber-400 text-slate-950 ring-4 ring-amber-400/25'
                  : 'bg-agency-800 text-ink-muted'
              }`}
            >
              {done ? '✓' : i + 1}
            </div>
            <span
              className={`hidden text-xs font-semibold sm:inline ${
                now ? 'text-ink-primary' : 'text-ink-muted'
              }`}
            >
              {label}
            </span>
          </div>
          {i < labels.length - 1 && (
            <div className={`h-0.5 w-4 rounded sm:w-7 ${done ? 'bg-emerald-500' : 'bg-agency-700'}`} />
          )}
        </React.Fragment>
      );
    })}
  </div>
);

/* ------------------------------------------------------------- Animated bar */

export const MetricBar: React.FC<{ label: string; value: number; tone: 'emerald' | 'amber' | 'rose' | 'blue' }> = ({
  label,
  value,
  tone,
}) => {
  const bg = {
    emerald: 'var(--accent-emerald)',
    amber: 'var(--accent-amber)',
    rose: 'var(--accent-rose)',
    blue: 'var(--accent-blue)',
  }[tone];
  return (
    <div>
      <div className="mb-1 flex items-baseline justify-between">
        <span className="text-xs font-bold uppercase tracking-wide text-ink-secondary">{label}</span>
        <span className="font-mono text-sm font-extrabold text-ink-primary tabular-nums">{Math.round(value)}%</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-agency-800">
        <div className="vdy-bar-fill h-full rounded-full" style={{ width: `${value}%`, background: bg }} />
      </div>
    </div>
  );
};

/* ------------------------------------------------------- Neon action button */

export const GameButton: React.FC<{
  onClick?: () => void;
  disabled?: boolean;
  tone?: 'amber' | 'emerald' | 'slate';
  size?: 'md' | 'lg';
  children: React.ReactNode;
  className?: string;
}> = ({ onClick, disabled, tone = 'amber', size = 'md', children, className = '' }) => {
  const tones = {
    amber: 'bg-amber-400 hover:bg-amber-300 text-slate-950 shadow-amber-500/30',
    emerald: 'bg-emerald-500 hover:bg-emerald-400 text-white shadow-emerald-500/30',
    slate: 'bg-agency-800 hover:bg-agency-700 text-ink-primary border border-agency-700 shadow-black/20',
  }[tone];
  const pad = size === 'lg' ? 'px-8 py-3.5 text-base' : 'px-5 py-2.5 text-sm';
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`inline-flex items-center justify-center gap-2 rounded-2xl font-extrabold tracking-wide shadow-lg transition-all active:scale-95 disabled:cursor-not-allowed disabled:opacity-50 ${tones} ${pad} ${className}`}
    >
      {children}
    </button>
  );
};
