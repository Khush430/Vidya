import React from 'react';
import { PlayerState } from '../types';
import {
  Shield,
  Search,
  Flame,
  Award,
  BarChart3,
  HelpCircle,
  Settings,
  Layers,
  Sun,
  Moon,
  X
} from 'lucide-react';

interface HeaderProps {
  state: PlayerState | null;
  activeRoute: string;
  isMock: boolean;
  onDismissMock: () => void;
  mockDismissed: boolean;
  theme: string;
  onToggleTheme: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  state,
  activeRoute,
  isMock,
  onDismissMock,
  mockDismissed,
  theme,
  onToggleTheme
}) => {
  const xpPercent = state
    ? Math.min(100, Math.round((state.xp_into_rank / (state.xp_for_next || 1)) * 100))
    : 0;

  const navLinks = [
    { hash: '#/', label: 'Desk', icon: Search },
    { hash: '#/syllabus', label: 'Case Map', icon: Layers },
    {
      hash: '#/reviews',
      label: 'Flashcards',
      icon: HelpCircle,
      badge: state && state.reviews_due > 0 ? state.reviews_due : undefined
    },
    { hash: '#/stats', label: 'Analytics', icon: BarChart3 },
    { hash: '#/badges', label: 'Insignias', icon: Award },
    { hash: '#/settings', label: 'Dossier Config', icon: Settings }
  ];

  const isLight =
    theme === 'light' ||
    (theme === 'system' && window.matchMedia('(prefers-color-scheme: light)').matches);

  return (
    <header className="sticky top-0 z-40 bg-agency-900/95 backdrop-blur-md border-b border-agency-700 px-4 py-2.5 transition-colors shadow-sm">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        {/* Brand & Agency Title */}
        <div className="flex items-center justify-between">
          <a
            href="#/"
            className="flex items-center gap-2.5 group focus:outline-none focus:ring-2 focus:ring-amber-500/50 rounded-lg p-1"
          >
            <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-amber-600 to-amber-800 flex items-center justify-center shadow-md border border-amber-500/40 group-hover:border-amber-400 transition-colors">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="text-xs uppercase tracking-widest text-amber-600 dark:text-amber-400 font-mono font-bold">
                  AGENCY ARCHIVES
                </span>
                <span className="text-[10px] bg-agency-800 border border-agency-700 px-1.5 py-0.2 rounded text-ink-secondary font-mono">
                  v2.4
                </span>
              </div>
              <h1 className="text-base font-extrabold tracking-tight text-ink-primary group-hover:text-amber-600 dark:group-hover:text-amber-300 transition-colors flex items-center gap-1">
                VIDYA <span className="text-xs font-medium text-ink-muted">DATA DETECTIVE</span>
              </h1>
            </div>
          </a>

          {/* Mobile Right Controls */}
          <div className="flex items-center gap-2 md:hidden">
            <button
              onClick={onToggleTheme}
              className="p-2 rounded-lg bg-agency-800 text-ink-secondary border border-agency-700 hover:text-ink-primary transition-colors"
              title="Toggle theme mode"
              aria-label="Toggle theme mode"
            >
              {isLight ? <Moon className="w-4 h-4 text-amber-700" /> : <Sun className="w-4 h-4 text-amber-400" />}
            </button>
          </div>
        </div>

        {/* Center / Navigation Links */}
        <nav className="flex items-center gap-1 overflow-x-auto pb-1 md:pb-0 text-sm" aria-label="Main Navigation">
          {navLinks.map((link) => {
            const Icon = link.icon;
            const isActive =
              link.hash === '#/'
                ? activeRoute === '#/' || activeRoute === ''
                : activeRoute.startsWith(link.hash);

            return (
              <a
                key={link.hash}
                href={link.hash}
                className={`relative px-3 py-1.5 rounded-lg font-semibold flex items-center gap-1.5 whitespace-nowrap transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-amber-500/40 ${
                  isActive
                    ? 'bg-agency-800 text-amber-700 dark:text-amber-300 border border-amber-500/40 shadow-sm'
                    : 'text-ink-muted hover:text-ink-primary hover:bg-agency-850'
                }`}
              >
                <Icon
                  className={`w-4 h-4 ${
                    isActive ? 'text-amber-600 dark:text-amber-400' : 'text-ink-muted'
                  }`}
                />
                <span>{link.label}</span>
                {link.badge !== undefined && (
                  <span className="ml-0.5 px-1.5 py-0.5 text-[10px] font-bold rounded-full bg-amber-500 text-slate-950 font-mono animate-pulse">
                    {link.badge}
                  </span>
                )}
              </a>
            );
          })}
        </nav>

        {/* Right Status / Rank XP & Streak */}
        <div className="flex items-center gap-3">
          {state && (
            <div className="flex items-center gap-3 bg-agency-850 px-3 py-1.5 rounded-xl border border-agency-700 shadow-inner">
              {/* Rank & Level */}
              <div className="flex items-center gap-2">
                <div className="p-1.5 rounded-lg bg-amber-500/15 border border-amber-500/30 text-amber-600 dark:text-amber-400">
                  <Shield className="w-4 h-4" />
                </div>
                <div className="text-left">
                  <div className="text-xs font-bold text-ink-primary leading-none">
                    {state.rank.name}
                  </div>
                  <div className="text-[10px] text-amber-700 dark:text-amber-400 font-mono font-semibold mt-0.5">
                    {state.next_rank ? `Next: ${state.next_rank}` : 'Top Rank'}
                  </div>
                </div>
              </div>

              {/* XP Meter */}
              <div className="w-24 hidden lg:block">
                <div className="flex justify-between text-[10px] font-mono text-ink-muted mb-0.5">
                  <span>{state.xp_into_rank} XP</span>
                  <span>{state.xp_for_next}</span>
                </div>
                <div className="w-full h-1.5 bg-agency-700 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-amber-600 to-amber-400 transition-all duration-500 rounded-full"
                    style={{ width: `${xpPercent}%` }}
                  />
                </div>
              </div>

              {/* Streak */}
              <div
                className="flex items-center gap-1 pl-2 border-l border-agency-700 text-xs font-mono font-bold text-amber-600 dark:text-amber-400"
                title={`Current streak: ${state.streak} days (Record: ${state.best_streak})`}
              >
                <Flame className="w-4 h-4 text-amber-500 fill-amber-500/30 animate-pulse" />
                <span>{state.streak}d</span>
              </div>
            </div>
          )}

          {/* Theme switcher */}
          <button
            onClick={onToggleTheme}
            className="hidden md:flex items-center gap-1.5 px-2.5 py-2 rounded-lg bg-agency-800 text-ink-secondary border border-agency-700 hover:text-ink-primary hover:bg-agency-700 transition-colors focus:ring-2 focus:ring-amber-500/40 text-xs font-mono"
            title="Switch between Dark Ink and Day Paper mode"
            aria-label="Toggle theme"
          >
            {isLight ? (
              <>
                <Moon className="w-3.5 h-3.5 text-amber-700" />
                <span>Night</span>
              </>
            ) : (
              <>
                <Sun className="w-3.5 h-3.5 text-amber-400" />
                <span>Day</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* Mock Mode Pill */}
      {isMock && !mockDismissed && (
        <div className="fixed bottom-3 right-3 z-50 flex items-center gap-2 bg-agency-900 border border-amber-500/60 text-ink-primary text-xs px-3.5 py-1.5 rounded-full shadow-xl backdrop-blur-md animate-in fade-in">
          <div className="w-2 h-2 rounded-full bg-amber-500 animate-ping" />
          <span className="font-mono font-semibold text-amber-700 dark:text-amber-300">
            Mock Data (Local Sandbox)
          </span>
          <button
            onClick={onDismissMock}
            className="ml-1 text-ink-muted hover:text-ink-primary p-0.5 rounded focus:outline-none"
            aria-label="Dismiss mock indicator"
            title="Dismiss notice"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      )}
    </header>
  );
};
