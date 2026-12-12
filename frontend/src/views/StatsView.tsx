import React, { useState, useEffect } from 'react';
import { StatsAnalytics } from '../types';
import { getStats } from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { BarChart3, Target, Sparkles, Brain, Lightbulb, Award } from 'lucide-react';

export const StatsView: React.FC = () => {
  const [stats, setStats] = useState<StatsAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getStats()
      .then((data) => {
        setStats(data);
        setLoading(false);
      })
      .catch(() => {
        setLoading(false);
      });
  }, []);

  if (loading || !stats) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] space-y-4">
        <div className="w-8 h-8 border-4 border-amber-500 border-t-transparent rounded-full animate-spin" />
        <p className="font-mono text-sm text-ink-muted">Compiling Investigation Analytics...</p>
      </div>
    );
  }

  const masteryPct = Math.round((stats.methods_mastered / stats.methods_available) * 100);

  return (
    <div className="space-y-6 pb-12 animate-in fade-in duration-300">
      <div className="space-y-1">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-agency-800 border border-agency-700 text-amber-700 dark:text-amber-400 text-xs font-mono font-bold">
          <BarChart3 className="w-3.5 h-3.5" />
          <span>FORENSIC TELEMETRY</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
          Learning Analytics & Mastery
        </h2>
        <p className="text-ink-secondary text-sm max-w-2xl">
          Quantitative telemetry evaluating your algorithmic precision, hint reliance, and mastered Python patterns.
        </p>
      </div>

      {/* Top 3 KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Predict Accuracy */}
        <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-2">
          <div className="flex items-center justify-between text-ink-muted">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">
              Predict Accuracy
            </span>
            <Target className="w-4 h-4 text-amber-600 dark:text-amber-400" />
          </div>
          <div className="text-3xl font-extrabold text-ink-primary font-mono">
            {stats.predict_accuracy}%
          </div>
          <div className="text-xs text-ink-muted">
            Across {stats.predict_total} mental code tracing challenges
          </div>
        </div>

        {/* Avg Hints Used */}
        <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-2">
          <div className="flex items-center justify-between text-ink-muted">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">
              Hint Dependency
            </span>
            <Lightbulb className="w-4 h-4 text-amber-500" />
          </div>
          <div className="text-3xl font-extrabold text-ink-primary font-mono">
            {stats.avg_hints_per_case}{' '}
            <span className="text-xs font-normal text-ink-muted">/ case</span>
          </div>
          <div className="text-xs text-ink-muted">Below the agency target threshold of 1.0</div>
        </div>

        {/* Methods Mastered */}
        <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-2">
          <div className="flex items-center justify-between text-ink-muted">
            <span className="text-xs font-mono uppercase tracking-wider font-semibold">
              Method Mastery
            </span>
            <Sparkles className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div className="text-3xl font-extrabold text-ink-primary font-mono">
            {stats.methods_mastered} / {stats.methods_available}
          </div>
          <div className="text-xs text-ink-muted">
            {masteryPct}% of all algorithmic alternatives
          </div>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Cases by Topic Category */}
        <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-4">
          <div className="text-sm font-bold text-ink-primary flex items-center gap-2">
            <Brain className="w-4 h-4 text-amber-600 dark:text-amber-400" />
            <span>Cases solved per chapter</span>
          </div>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.cases_by_difficulty}>
                <XAxis dataKey="category" stroke="#64748b" fontSize={11} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={11} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--bg-900)',
                    borderColor: 'var(--bg-700)',
                    color: 'var(--text-primary)',
                    borderRadius: 8,
                    fontSize: 12
                  }}
                />
                <Bar dataKey="count" fill="#f59e0b" radius={[4, 4, 0, 0]} isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Accuracy Over Time */}
        <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-4">
          <div className="text-sm font-bold text-ink-primary flex items-center gap-2">
            <Target className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
            <span>Chapter progress (%)</span>
          </div>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.accuracy_over_time}>
                <XAxis dataKey="week" stroke="#64748b" fontSize={11} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={11} tickLine={false} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: 'var(--bg-900)',
                    borderColor: 'var(--bg-700)',
                    color: 'var(--text-primary)',
                    borderRadius: 8,
                    fontSize: 12
                  }}
                />
                <Bar dataKey="accuracy" fill="#10b981" radius={[4, 4, 0, 0]} isAnimationActive={false}>
                  {stats.accuracy_over_time.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={
                        index === stats.accuracy_over_time.length - 1 ? '#059669' : '#10b981'
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Concepts Learned Chips */}
      <div className="p-5 rounded-2xl bg-agency-900 border border-agency-700 shadow-md space-y-3">
        <div className="text-sm font-bold text-ink-primary flex items-center gap-2">
          <Award className="w-4 h-4 text-purple-600 dark:text-purple-400" />
          <span>Verified Python Syntax & Concepts Learned</span>
        </div>
        <div className="flex flex-wrap gap-2 pt-1">
          {stats.concepts_learned.map((concept) => (
            <span
              key={concept}
              className="px-3 py-1.5 rounded-xl bg-agency-850 text-ink-primary border border-agency-700 text-xs font-mono flex items-center gap-1.5 shadow-sm"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
              <span>{concept}</span>
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};
