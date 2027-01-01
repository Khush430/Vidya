import React from 'react';
import { PlayerState } from '../types';
import {
  Shield,
  Flame,
  CheckCircle2,
  HelpCircle,
  Award,
  Sparkles,
  ArrowRight,
  BookCheck
} from 'lucide-react';

interface DashboardViewProps {
  state: PlayerState;
  onNavigate: (hash: string) => void;
}

export const DashboardView: React.FC<DashboardViewProps> = ({ state, onNavigate }) => {
  const xpPercent = Math.min(100, Math.round((state.xp_into_rank / (state.xp_for_next || 1)) * 100));

  return (
    <div className="space-y-6 pb-12 animate-in fade-in duration-300">
      {/* Welcoming Officer Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-agency-900 via-agency-850 to-agency-800 border border-agency-700 p-6 sm:p-8 shadow-lg">
        <div className="absolute right-0 top-0 w-96 h-96 bg-amber-500/10 rounded-full blur-3xl pointer-events-none" />

        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-500/15 border border-amber-500/30 text-amber-800 dark:text-amber-300 text-xs font-mono font-bold">
              <Sparkles className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
              <span>ACTIVE DETECTIVE DOSSIER</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
              Investigator Bureau Console
            </h2>
            <p className="text-ink-secondary text-sm sm:text-base leading-relaxed">
              Welcome back to headquarters. Solve cases by writing forensic Python, predicting algorithmic output, and decrypting hidden syndicate data.
            </p>
          </div>

          {/* Officer Rank Badge Card */}
          <div className="bg-agency-950/90 backdrop-blur-md rounded-2xl p-5 border border-agency-700 shadow-md flex items-center gap-4 min-w-[280px]">
            <div className="w-14 h-14 rounded-2xl bg-amber-500/15 border border-amber-500/40 flex items-center justify-center text-amber-600 dark:text-amber-400 shadow-inner">
              <Shield className="w-7 h-7" />
            </div>
            <div className="flex-1">
              <div className="text-[11px] font-mono text-amber-700 dark:text-amber-400 font-bold uppercase tracking-wider">
                CURRENT COMMISSION
              </div>
              <div className="text-base font-bold text-ink-primary">{state.rank.name}</div>
              <div className="text-xs text-ink-muted mt-0.5 font-mono">
                {state.next_rank ? `next: ${state.next_rank}` : 'Top Rank Master'}
              </div>
              {/* Progress bar */}
              <div className="w-full bg-agency-800 h-2 rounded-full mt-2.5 overflow-hidden">
                <div
                  className="bg-gradient-to-r from-amber-600 to-amber-400 h-full rounded-full transition-all duration-700"
                  style={{ width: `${xpPercent}%` }}
                />
              </div>
              <div className="flex justify-between text-[10px] font-mono text-ink-muted mt-1">
                <span>{state.xp_into_rank} XP</span>
                <span>{state.xp_for_next} for next</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Continuation Mission Card */}
      {state.current_id ? (
        <div className="relative group rounded-3xl bg-agency-900 border-2 border-amber-500/50 p-6 sm:p-7 shadow-lg hover:border-amber-500 transition-all duration-300">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-amber-500 text-slate-950 uppercase tracking-wide">
                  CURRENT CASE IN PROGRESS
                </span>
                <span className="text-xs font-mono text-ink-muted">ID: {state.current_id}</span>
              </div>
              <h3 className="text-xl sm:text-2xl font-bold text-ink-primary group-hover:text-amber-700 dark:group-hover:text-amber-300 transition-colors">
                Continue: {state.current_title || 'your next case'}
              </h3>
              <p className="text-sm text-ink-secondary max-w-2xl leading-relaxed">
                {state.current_concepts && state.current_concepts.length > 0 ? `Skills in this case: ${state.current_concepts.join(', ')}` : 'Open the case file to read the story.'}
              </p>
            </div>

            <div className="flex flex-col gap-2">
              <button
                onClick={() => onNavigate(`#/play/${state.current_id}`)}
                className="vdy-glow inline-flex items-center justify-center gap-2 px-7 py-4 rounded-2xl bg-amber-400 hover:bg-amber-300 text-slate-950 font-extrabold text-base tracking-wide shadow-lg active:scale-95 transition-all duration-150 whitespace-nowrap"
              >
                <span>▶ Play mission</span>
              </button>
              <button
                onClick={() => onNavigate(`#/case/${state.current_id}`)}
                className="inline-flex items-center justify-center gap-2 px-6 py-2 rounded-xl bg-agency-800 hover:bg-agency-700 text-ink-secondary font-semibold text-xs tracking-wide border border-agency-700 active:scale-95 transition-all whitespace-nowrap"
              >
                <span>Classic case file</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="rounded-3xl bg-emerald-500/10 border border-emerald-500/40 p-6 text-center space-y-3">
          <Sparkles className="w-10 h-10 text-emerald-600 dark:text-emerald-400 mx-auto" />
          <h3 className="text-xl font-bold text-ink-primary">All Built Cases Solved!</h3>
          <p className="text-sm text-ink-secondary max-w-lg mx-auto">
            You have solved every currently built mission in the bureau archive. Review flashcards or check planned chapters in the Case Map.
          </p>
        </div>
      )}

      {/* Review Call to Action if due */}
      {state.reviews_due > 0 && (
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-2xl bg-blue-500/10 border border-blue-500/35">
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-xl bg-blue-500/20 text-blue-700 dark:text-blue-300">
              <HelpCircle className="w-5 h-5" />
            </div>
            <div>
              <div className="text-sm font-bold text-ink-primary">
                {state.reviews_due} Spaced Repetition Questions Due Today
              </div>
              <div className="text-xs text-ink-secondary">
                Reinforce forensic Python concepts before memory intervals decay.
              </div>
            </div>
          </div>
          <button
            onClick={() => onNavigate('#/reviews')}
            className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs tracking-wide shadow transition-colors self-start sm:self-auto"
          >
            Review Now
          </button>
        </div>
      )}

      {/* Stat Tiles */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
        {/* Streak */}
        <div className="bg-agency-900 border border-agency-700 rounded-2xl p-4 shadow-sm">
          <div className="flex items-center justify-between text-ink-muted mb-2">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">Streak</span>
            <Flame className="w-4 h-4 text-amber-500" />
          </div>
          <div className="text-2xl font-extrabold text-ink-primary font-mono">
            {state.streak} <span className="text-xs font-normal text-ink-muted">days</span>
          </div>
          <div className="text-[11px] text-ink-muted mt-1">Best: {state.best_streak} days</div>
        </div>

        {/* Cases Solved */}
        <div className="bg-agency-900 border border-agency-700 rounded-2xl p-4 shadow-sm">
          <div className="flex items-center justify-between text-ink-muted mb-2">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">Cases</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div className="text-2xl font-extrabold text-ink-primary font-mono">
            {state.cases_solved}{' '}
            <span className="text-xs font-normal text-ink-muted">/ {state.total_cases}</span>
          </div>
          <div className="text-[11px] text-ink-muted mt-1">Missions solved</div>
        </div>

        {/* Methods Mastered */}
        <div className="bg-agency-900 border border-agency-700 rounded-2xl p-4 shadow-sm">
          <div className="flex items-center justify-between text-ink-muted mb-2">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">Methods</span>
            <Sparkles className="w-4 h-4 text-amber-600 dark:text-amber-400" />
          </div>
          <div className="text-2xl font-extrabold text-ink-primary font-mono">
            {state.methods_mastered}
          </div>
          <div className="text-[11px] text-ink-muted mt-1">Approaches mastered</div>
        </div>

        {/* Badges Earned */}
        <div className="bg-agency-900 border border-agency-700 rounded-2xl p-4 shadow-sm">
          <div className="flex items-center justify-between text-ink-muted mb-2">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">Badges</span>
            <Award className="w-4 h-4 text-purple-600 dark:text-purple-400" />
          </div>
          <div className="text-2xl font-extrabold text-ink-primary font-mono">{state.badges_count}</div>
          <div className="text-[11px] text-ink-muted mt-1">Bureau commendations</div>
        </div>

        {/* Reviews Due */}
        <div className="bg-agency-900 border border-agency-700 rounded-2xl p-4 shadow-sm col-span-2 sm:col-span-1">
          <div className="flex items-center justify-between text-ink-muted mb-2">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">Reviews</span>
            <BookCheck className="w-4 h-4 text-blue-600 dark:text-blue-400" />
          </div>
          <div className="text-2xl font-extrabold text-ink-primary font-mono">
            {state.reviews_due}
          </div>
          <div className="text-[11px] text-ink-muted mt-1">Due for recall today</div>
        </div>
      </div>
    </div>
  );
};
