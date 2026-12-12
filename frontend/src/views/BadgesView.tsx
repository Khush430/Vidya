import React, { useState, useEffect } from 'react';
import { BadgeItem } from '../types';
import { getBadges } from '../services/api';
import { Award, Sparkles, Brain, Flame, ShieldAlert, Cpu, Radio, CheckCircle } from 'lucide-react';

const ICON_MAP: Record<string, any> = {
  Sparkles,
  Radio,
  Brain,
  Cpu,
  ShieldAlert,
  Flame,
  Award
};

export const BadgesView: React.FC = () => {
  const [badges, setBadges] = useState<BadgeItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getBadges()
      .then((data) => {
        setBadges(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] space-y-4">
        <div className="w-8 h-8 border-4 border-amber-500 border-t-transparent rounded-full animate-spin" />
        <p className="font-mono text-sm text-ink-muted">Auditing Bureau Insignias...</p>
      </div>
    );
  }

  const earnedCount = badges.filter((b) => b.earned).length;

  return (
    <div className="space-y-6 pb-12 animate-in fade-in duration-300">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-agency-700 pb-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-agency-800 border border-agency-700 text-amber-700 dark:text-amber-400 text-xs font-mono font-bold mb-1">
            <Award className="w-3.5 h-3.5" />
            <span>HONOURS & COMMENDATIONS</span>
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
            Agency Badges & Insignias
          </h2>
          <p className="text-ink-secondary text-sm">
            Recognitions bestowed by the Bureau Commissioner for algorithmic craftsmanship.
          </p>
        </div>

        <div className="px-4 py-2 rounded-2xl bg-agency-900 border border-agency-700 font-mono text-xs text-ink-secondary">
          Earned:{' '}
          <span className="text-amber-600 dark:text-amber-400 font-bold">{earnedCount}</span> /{' '}
          {badges.length}
        </div>
      </div>

      {/* Badges Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {badges.map((b) => {
          const Icon = ICON_MAP[b.icon] || Award;

          return (
            <div
              key={b.id}
              className={`relative rounded-3xl p-6 border transition-all duration-300 flex flex-col justify-between ${
                b.earned
                  ? 'bg-agency-900 border-amber-500/50 shadow-lg'
                  : 'bg-agency-900/50 border-agency-700 opacity-65 hover:opacity-90'
              }`}
            >
              <div>
                <div className="flex items-start justify-between gap-3 mb-4">
                  <div
                    className={`w-14 h-14 rounded-2xl flex items-center justify-center border shadow-inner ${
                      b.earned
                        ? 'bg-amber-500/15 border-amber-500/40 text-amber-600 dark:text-amber-400'
                        : 'bg-agency-850 border-agency-700 text-ink-muted'
                    }`}
                  >
                    <Icon className="w-7 h-7" />
                  </div>

                  <span
                    className={`text-[10px] font-mono px-2.5 py-0.5 rounded-full font-bold uppercase ${
                      b.earned
                        ? 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30'
                        : 'bg-agency-800 text-ink-muted border border-agency-700'
                    }`}
                  >
                    {b.category}
                  </span>
                </div>

                <h3
                  className={`text-lg font-bold leading-tight ${
                    b.earned ? 'text-ink-primary' : 'text-ink-secondary'
                  }`}
                >
                  {b.name}
                </h3>
                <p className="text-xs text-ink-secondary mt-2 leading-relaxed">{b.description}</p>
              </div>

              <div className="pt-4 mt-4 border-t border-agency-700/70 flex items-center justify-between text-xs font-mono">
                <span className="text-amber-700 dark:text-amber-400 font-bold">
                  +{b.xp_reward} XP
                </span>
                {b.earned ? (
                  <span className="text-emerald-700 dark:text-emerald-400 font-semibold flex items-center gap-1">
                    <CheckCircle className="w-3.5 h-3.5" />
                    <span>{b.earned_date || 'Earned'}</span>
                  </span>
                ) : (
                  <span className="text-ink-muted">Locked</span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
