import React, { useState } from 'react';
import { postReset } from '../services/api';
import { Settings, ShieldAlert, Moon, Sun, Monitor } from 'lucide-react';

interface SettingsViewProps {
  theme: string;
  onSetTheme: (t: string) => void;
  reduceMotion: boolean;
  onSetReduceMotion: (v: boolean) => void;
  onRefreshState: () => void;
  onShowToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

export const SettingsView: React.FC<SettingsViewProps> = ({
  theme,
  onSetTheme,
  reduceMotion,
  onSetReduceMotion,
  onRefreshState,
  onShowToast
}) => {
  const [resetInput, setResetInput] = useState('');
  const [isResetting, setIsResetting] = useState(false);

  const handleReset = async (e: React.FormEvent) => {
    e.preventDefault();
    if (resetInput !== 'RESET') {
      onShowToast('Please type RESET in capital letters to confirm.', 'error');
      return;
    }

    setIsResetting(true);
    try {
      await postReset();
      Object.keys(localStorage).forEach((key) => {
        if (key.startsWith('vidya_code_')) {
          localStorage.removeItem(key);
        }
      });
      onRefreshState();
      setResetInput('');
      onShowToast('Bureau records cleared. Progress reset to baseline.', 'info');
    } catch (err: any) {
      onShowToast(err.message || 'Reset failed', 'error');
    } finally {
      setIsResetting(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8 pb-16 animate-in fade-in duration-300">
      <div className="space-y-1">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-agency-800 border border-agency-700 text-amber-700 dark:text-amber-400 text-xs font-mono font-bold">
          <Settings className="w-3.5 h-3.5" />
          <span>PREFERENCES & DOSSIER CONTROLS</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
          Bureau Settings
        </h2>
        <p className="text-ink-secondary text-sm">
          Adjust visual themes, motion tolerances, or reset training dossiers.
        </p>
      </div>

      {/* Visual Configuration */}
      <div className="p-6 rounded-3xl bg-agency-900 border border-agency-700 space-y-6 shadow-md">
        <h3 className="text-base font-bold text-ink-primary">Visual & Accessibility</h3>

        {/* Theme Picker (Dark / Light / System) */}
        <div className="space-y-2">
          <label className="text-xs font-mono font-bold text-ink-muted">INTERFACE THEME</label>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <button
              onClick={() => onSetTheme('dark')}
              className={`p-3.5 rounded-2xl border text-sm font-semibold flex items-center justify-center gap-2 transition-all ${
                theme === 'dark'
                  ? 'bg-agency-800 text-amber-700 dark:text-amber-300 border-amber-500 shadow-sm'
                  : 'bg-agency-850 text-ink-muted border-agency-700 hover:text-ink-primary'
              }`}
            >
              <Moon className="w-4 h-4 text-amber-600 dark:text-amber-400" />
              <span>Dark Ink</span>
            </button>

            <button
              onClick={() => onSetTheme('light')}
              className={`p-3.5 rounded-2xl border text-sm font-semibold flex items-center justify-center gap-2 transition-all ${
                theme === 'light'
                  ? 'bg-agency-800 text-amber-700 dark:text-amber-300 border-amber-500 shadow-sm'
                  : 'bg-agency-850 text-ink-muted border-agency-700 hover:text-ink-primary'
              }`}
            >
              <Sun className="w-4 h-4 text-amber-600 dark:text-amber-400" />
              <span>Evidence Paper</span>
            </button>

            <button
              onClick={() => onSetTheme('system')}
              className={`p-3.5 rounded-2xl border text-sm font-semibold flex items-center justify-center gap-2 transition-all ${
                theme === 'system'
                  ? 'bg-agency-800 text-amber-700 dark:text-amber-300 border-amber-500 shadow-sm'
                  : 'bg-agency-850 text-ink-muted border-agency-700 hover:text-ink-primary'
              }`}
            >
              <Monitor className="w-4 h-4 text-amber-600 dark:text-amber-400" />
              <span>System Auto</span>
            </button>
          </div>
        </div>

        {/* Reduce Motion */}
        <div className="flex items-center justify-between pt-2 border-t border-agency-700">
          <div>
            <div className="text-sm font-bold text-ink-primary">Reduce Motion</div>
            <div className="text-xs text-ink-muted">Disable stamps and pulse animations</div>
          </div>
          <button
            onClick={() => onSetReduceMotion(!reduceMotion)}
            className={`w-12 h-6 flex items-center rounded-full p-1 transition-colors ${
              reduceMotion ? 'bg-amber-500' : 'bg-agency-700'
            }`}
          >
            <div
              className={`bg-white w-4 h-4 rounded-full shadow-md transform transition-transform ${
                reduceMotion ? 'translate-x-6' : 'translate-x-0'
              }`}
            />
          </button>
        </div>
      </div>

      {/* Danger Zone: Reset Progress */}
      <div className="p-6 rounded-3xl bg-rose-500/10 border border-rose-500/40 space-y-4 shadow-md">
        <div className="flex items-center gap-2 text-rose-700 dark:text-rose-400 font-bold text-base">
          <ShieldAlert className="w-5 h-5" />
          <span>Danger Zone: Reset All Progress</span>
        </div>
        <p className="text-xs text-ink-secondary leading-relaxed">
          Resetting will clear your earned XP, detective rank, streak, review schedules, and saved code files across all cases. This action cannot be undone.
        </p>

        <form onSubmit={handleReset} className="space-y-3 pt-2">
          <label className="text-xs font-mono text-ink-secondary block">
            Type <span className="font-bold text-rose-700 dark:text-rose-400">RESET</span> to confirm:
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              value={resetInput}
              onChange={(e) => setResetInput(e.target.value)}
              placeholder="RESET"
              className="flex-1 px-3 py-2 bg-agency-paper border border-agency-700 rounded-xl text-xs font-mono text-ink-primary focus:outline-none focus:ring-2 focus:ring-rose-500/40"
            />
            <button
              type="submit"
              disabled={resetInput !== 'RESET' || isResetting}
              className="px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {isResetting ? 'Wiping Files...' : 'Confirm Reset'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
