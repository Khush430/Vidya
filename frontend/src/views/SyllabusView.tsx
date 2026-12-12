import React from 'react';
import { Chapter } from '../types';
import { Layers, Lock, Star, CheckCircle2, ShieldAlert, Sparkles, Terminal } from 'lucide-react';

interface SyllabusViewProps {
  chapters: Chapter[];
  onSelectCase: (caseId: string) => void;
}

export const SyllabusView: React.FC<SyllabusViewProps> = ({ chapters, onSelectCase }) => {
  // Group chapters by phase
  const phases = chapters.reduce((acc, ch) => {
    if (!acc[ch.phase]) {
      acc[ch.phase] = [];
    }
    acc[ch.phase].push(ch);
    return acc;
  }, {} as Record<string, Chapter[]>);

  return (
    <div className="space-y-8 pb-12 animate-in fade-in duration-300">
      <div className="space-y-2">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-agency-800 border border-agency-700 text-amber-700 dark:text-amber-400 text-xs font-mono font-bold">
          <Layers className="w-3.5 h-3.5" />
          <span>BUREAU TRAINING CURRICULUM</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
          Case Map & Field Operations
        </h2>
        <p className="text-ink-secondary text-sm max-w-2xl">
          Follow the operational trail from basic syntax hygiene through nested dictionaries, graph nodes, and data forensics.
        </p>
      </div>

      {Object.entries(phases).map(([phaseName, phaseChapters]) => (
        <section key={phaseName} className="space-y-4">
          <h3 className="text-sm font-mono uppercase tracking-widest text-amber-700 dark:text-amber-400 font-bold border-b border-agency-700 pb-2">
            {phaseName}
          </h3>

          <div className="space-y-6">
            {phaseChapters.map((chapter) => {
              const isPlanned = chapter.status === 'planned';
              const progressPct =
                chapter.built_missions > 0
                  ? Math.round((chapter.solved_missions / chapter.built_missions) * 100)
                  : 0;

              return (
                <div
                  key={chapter.id}
                  className={`rounded-2xl border transition-all duration-200 overflow-hidden ${
                    isPlanned
                      ? 'bg-agency-900/50 border-agency-700/70 opacity-75'
                      : 'bg-agency-900 border-agency-700 shadow-md'
                  }`}
                >
                  {/* Chapter Header */}
                  <div className="p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-agency-700 bg-agency-850/50">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-mono font-bold text-amber-700 dark:text-amber-400 uppercase">
                          {chapter.codename}
                        </span>
                        <span className="text-xs text-ink-muted">• Chapter {chapter.number}</span>
                        {isPlanned && (
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-agency-800 text-ink-muted border border-agency-700">
                            PLANNED EXPANSION
                          </span>
                        )}
                      </div>
                      <h4 className="text-lg font-bold text-ink-primary mt-1">{chapter.title}</h4>
                    </div>

                    {!isPlanned && (
                      <div className="flex items-center gap-3">
                        <div className="text-right">
                          <div className="text-xs font-mono text-ink-secondary font-semibold">
                            {chapter.solved_missions} / {chapter.built_missions} Solved
                          </div>
                          <div className="w-28 bg-agency-800 h-2 rounded-full mt-1 overflow-hidden">
                            <div
                              className="bg-emerald-500 h-full rounded-full transition-all"
                              style={{ width: `${progressPct}%` }}
                            />
                          </div>
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Planned Topics & Requirements */}
                  {isPlanned && (
                    <div className="p-5 space-y-3 bg-agency-900/40">
                      <div className="text-xs text-ink-muted font-mono">
                        Topics to be declassified:
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {chapter.topics?.map((topic) => (
                          <span
                            key={topic}
                            className="px-2.5 py-1 rounded-lg bg-agency-850 text-ink-secondary text-xs font-mono border border-agency-700"
                          >
                            {topic}
                          </span>
                        ))}
                      </div>
                      {chapter.needs && chapter.needs.length > 0 && (
                        <div className="flex items-center gap-2 pt-2 text-xs text-ink-muted font-mono">
                          <Terminal className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
                          <span>Requires pip packages: {chapter.needs.join(', ')}</span>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Active Cases Grid */}
                  {!isPlanned && (
                    <div className="divide-y divide-agency-700/70">
                      {chapter.cases.map((c) => {
                        const isDone = c.status === 'done';
                        const isCurrent = c.status === 'current';
                        const isLocked = c.status === 'locked';

                        return (
                          <div
                            key={c.id}
                            onClick={() => onSelectCase(c.id)}
                            className={`p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 cursor-pointer hover:bg-agency-850 transition-colors ${
                              isCurrent ? 'bg-amber-500/10' : ''
                            }`}
                          >
                            <div className="flex items-start sm:items-center gap-3">
                              {/* Status Icon */}
                              <div
                                className={`p-2 rounded-xl text-xs font-bold ${
                                  isDone
                                    ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 border border-emerald-500/30'
                                    : isCurrent
                                    ? 'bg-amber-500/20 text-amber-700 dark:text-amber-300 border border-amber-500/40 animate-pulse'
                                    : 'bg-agency-800 text-ink-muted border border-agency-700'
                                }`}
                              >
                                {isDone ? (
                                  <CheckCircle2 className="w-5 h-5" />
                                ) : isCurrent ? (
                                  <Sparkles className="w-5 h-5" />
                                ) : (
                                  <Lock className="w-5 h-5" />
                                )}
                              </div>

                              <div>
                                <div className="flex items-center gap-2 flex-wrap">
                                  <span className="text-xs font-mono font-bold text-ink-muted">
                                    CASE {c.number}
                                  </span>

                                  {c.kind === 'Bug Hunt' && (
                                    <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-700 dark:text-rose-300 border border-rose-500/35">
                                      Bug Hunt
                                    </span>
                                  )}
                                  {c.kind === 'Boss Case' && (
                                    <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-purple-500/15 text-purple-700 dark:text-purple-300 border border-purple-500/35 flex items-center gap-1">
                                      <ShieldAlert className="w-3 h-3" />
                                      Boss Case
                                    </span>
                                  )}

                                  {isCurrent && (
                                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-amber-500 text-slate-950 font-bold">
                                      CURRENT OBJECTIVE
                                    </span>
                                  )}
                                </div>
                                <h5 className="text-base font-bold text-ink-primary hover:text-amber-700 dark:hover:text-amber-300 transition-colors mt-0.5">
                                  {c.title}
                                </h5>

                                {/* Concepts chips */}
                                <div className="flex flex-wrap gap-1.5 mt-2">
                                  {c.concepts.map((cp) => (
                                    <span
                                      key={cp}
                                      className="text-[10px] font-mono px-2 py-0.5 rounded bg-agency-800 text-ink-secondary border border-agency-700/70"
                                    >
                                      {cp}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            </div>

                            {/* Stars for methods mastered */}
                            <div className="flex sm:flex-col items-center sm:items-end justify-between sm:justify-center gap-2 text-xs">
                              <div
                                className="flex items-center gap-1"
                                title={`${c.methods_mastered} of ${c.methods_total} algorithms mastered`}
                              >
                                {Array.from({ length: c.methods_total }).map((_, i) => (
                                  <Star
                                    key={i}
                                    className={`w-4 h-4 ${
                                      i < c.methods_mastered
                                        ? 'text-amber-500 fill-amber-500'
                                        : 'text-agency-600'
                                    }`}
                                  />
                                ))}
                              </div>
                              <span className="text-[11px] font-mono text-ink-muted font-medium">
                                {isLocked ? 'Open preview' : isDone ? 'Revisit Dossier' : 'Open Case'}
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
};
