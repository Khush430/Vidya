import React, { useState, useEffect, useCallback } from 'react';
import { PlayerState, Chapter } from './types';
import { getState, getSyllabus, subscribeMockStatus } from './services/api';
import { Header } from './components/Header';
import { ToastContainer, ToastMessage } from './components/Toast';
import { DashboardView } from './views/DashboardView';
import { SyllabusView } from './views/SyllabusView';
import { CaseView } from './views/CaseView';
import { PlayView } from './views/PlayView';
import { ReviewsView } from './views/ReviewsView';
import { StatsView } from './views/StatsView';
import { BadgesView } from './views/BadgesView';
import { SettingsView } from './views/SettingsView';

export default function App() {
  const [route, setRoute] = useState<string>(window.location.hash || '#/');
  const [playerState, setPlayerState] = useState<PlayerState | null>(null);
  const [syllabus, setSyllabus] = useState<Chapter[]>([]);
  const [isMock, setIsMock] = useState<boolean>(false);
  const [mockDismissed, setMockDismissed] = useState<boolean>(false);
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  // Preferences: 'dark' | 'light' | 'system'
  const [theme, setTheme] = useState<string>(() => localStorage.getItem('vidya_theme') || 'dark');
  const [reduceMotion, setReduceMotion] = useState<boolean>(
    () => localStorage.getItem('vidya_reduce_motion') === 'true'
  );

  // Sync theme with HTML root class
  useEffect(() => {
    const applyTheme = (mode: string) => {
      const prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
      const effective = mode === 'system' ? (prefersLight ? 'light' : 'dark') : mode;
      if (effective === 'light') {
        document.documentElement.classList.remove('dark');
        document.documentElement.classList.add('light');
      } else {
        document.documentElement.classList.remove('light');
        document.documentElement.classList.add('dark');
      }
    };

    applyTheme(theme);
    localStorage.setItem('vidya_theme', theme);

    const mediaQuery = window.matchMedia('(prefers-color-scheme: light)');
    const listener = () => {
      if (theme === 'system') applyTheme('system');
    };
    mediaQuery.addEventListener('change', listener);
    return () => mediaQuery.removeEventListener('change', listener);
  }, [theme]);

  // Motion preference
  useEffect(() => {
    localStorage.setItem('vidya_reduce_motion', String(reduceMotion));
  }, [reduceMotion]);

  // Show Toast
  const showToast = useCallback((text: string, type: 'success' | 'error' | 'info' = 'info') => {
    const id = Math.random().toString(36).substring(2, 9);
    setToasts((prev) => [...prev, { id, text, type }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 4500);
  }, []);

  const dismissToast = (id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  };

  // Fetch player state
  const refreshState = useCallback(() => {
    getState()
      .then((data) => setPlayerState(data))
      .catch((err) => showToast(err.message, 'error'));
  }, [showToast]);

  const refreshSyllabus = useCallback(() => {
    getSyllabus()
      .then((data) => setSyllabus(data))
      .catch((err) => showToast(err.message, 'error'));
  }, [showToast]);

  // Initial load & hash change listener
  useEffect(() => {
    refreshState();
    refreshSyllabus();

    const unsubscribeMock = subscribeMockStatus((active) => {
      setIsMock(active);
    });

    const handleHashChange = () => {
      setRoute(window.location.hash || '#/');
      window.scrollTo(0, 0);
    };

    window.addEventListener('hashchange', handleHashChange);
    return () => {
      unsubscribeMock();
      window.removeEventListener('hashchange', handleHashChange);
    };
  }, [refreshState, refreshSyllabus]);

  const navigate = (hash: string) => {
    window.location.hash = hash;
  };

  // Parse Case ID from hash like #/case/03_the_missing_payload
  let caseMatchId: string | null = null;
  if (route.startsWith('#/case/')) {
    caseMatchId = route.replace('#/case/', '');
  }

  // Game mode: #/play/54_yes_or_no
  let playMatchId: string | null = null;
  if (route.startsWith('#/play/')) {
    playMatchId = route.replace('#/play/', '');
  }

  return (
    <div className="min-h-screen flex flex-col bg-agency-950 text-ink-primary transition-colors duration-200">
      {/* Top Header */}
      <Header
        state={playerState}
        activeRoute={route}
        isMock={isMock}
        onDismissMock={() => setMockDismissed(true)}
        mockDismissed={mockDismissed}
        theme={theme}
        onToggleTheme={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
      />

      {/* Main View Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
        {playMatchId ? (
          <PlayView
            caseId={playMatchId}
            onRefreshState={refreshState}
            onNavigate={navigate}
            onShowToast={showToast}
          />
        ) : caseMatchId ? (
          <CaseView
            caseId={caseMatchId}
            onRefreshState={refreshState}
            onNavigate={navigate}
            onShowToast={showToast}
          />
        ) : route.startsWith('#/syllabus') ? (
          <SyllabusView chapters={syllabus} onSelectCase={(id) => navigate(`#/case/${id}`)} />
        ) : route.startsWith('#/reviews') ? (
          <ReviewsView
            onRefreshState={refreshState}
            onNavigate={navigate}
            onShowToast={showToast}
          />
        ) : route.startsWith('#/stats') ? (
          <StatsView />
        ) : route.startsWith('#/badges') ? (
          <BadgesView />
        ) : route.startsWith('#/settings') ? (
          <SettingsView
            theme={theme}
            onSetTheme={setTheme}
            reduceMotion={reduceMotion}
            onSetReduceMotion={setReduceMotion}
            onRefreshState={() => {
              refreshState();
              refreshSyllabus();
            }}
            onShowToast={showToast}
          />
        ) : (
          playerState && <DashboardView state={playerState} onNavigate={navigate} />
        )}
      </main>

      {/* Floating Toast Notification Container */}
      <ToastContainer toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
