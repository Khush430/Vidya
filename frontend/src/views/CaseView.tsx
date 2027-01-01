import React, { useState, useEffect } from 'react';
import { CaseData, CheckResult, HintResult } from '../types';
import { getCase, postPredict, postCheck, postHint, postNote } from '../services/api';
import { CodeEditor } from '../components/CodeEditor';
import { BriefingCard, NeedsBanner, StuckPanel } from '../components/HelpPanel';
import {
  Shield,
  Lightbulb,
  FileText,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  Brain,
  Sparkles,
  Award,
  ChevronDown,
  ChevronUp,
  Save,
  Lock
} from 'lucide-react';

interface CaseViewProps {
  caseId: string;
  onRefreshState: () => void;
  onNavigate: (hash: string) => void;
  onShowToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

export const CaseView: React.FC<CaseViewProps> = ({
  caseId,
  onRefreshState,
  onNavigate,
  onShowToast
}) => {
  const [caseData, setCaseData] = useState<CaseData | null>(null);
  const [loading, setLoading] = useState(true);
  const [checkLoading, setCheckLoading] = useState(false);
  const [checkResult, setCheckResult] = useState<CheckResult | null>(null);

  // Predict state
  const [predictGuess, setPredictGuess] = useState('');
  const [predictLoading, setPredictLoading] = useState(false);
  const [predictCollapsed, setPredictCollapsed] = useState(false);

  // Lesson collapse
  const [lessonCollapsed, setLessonCollapsed] = useState(false);

  // Active files map in memory
  const [workingFiles, setWorkingFiles] = useState<Record<string, string>>({});

  // Notes
  const [noteText, setNoteText] = useState('');
  const [isSavingNote, setIsSavingNote] = useState(false);

  // Hint dialog
  const [hintData, setHintData] = useState<HintResult | null>(null);
  const [hintLoading, setHintLoading] = useState(false);

  useEffect(() => {
    let isSubscribed = true;
    setLoading(true);
    setCheckResult(null);
    setHintData(null);

    getCase(caseId)
      .then((data) => {
        if (!isSubscribed) return;
        setCaseData(data);
        setWorkingFiles({ ...data.files });
        setNoteText(data.player_note || '');
        setPredictCollapsed(Boolean(data.predict?.settled));
        setLoading(false);
      })
      .catch((err) => {
        if (!isSubscribed) return;
        onShowToast(err.message || 'Failed to load case files', 'error');
        setLoading(false);
      });

    return () => {
      isSubscribed = false;
    };
  }, [caseId]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] space-y-4">
        <div className="w-10 h-10 border-4 border-amber-500 border-t-transparent rounded-full animate-spin" />
        <p className="font-mono text-sm text-ink-muted">Declassifying Case #{caseId} Dossier...</p>
      </div>
    );
  }

  if (!caseData) {
    return (
      <div className="p-8 text-center bg-agency-900 border border-agency-700 rounded-2xl">
        <h3 className="text-lg font-bold text-rose-600 dark:text-rose-400">File Not Found</h3>
        <p className="text-sm text-ink-muted mt-2">Could not locate case file ID: {caseId}</p>
        <button
          onClick={() => onNavigate('#/syllabus')}
          className="mt-4 px-4 py-2 rounded-xl bg-agency-800 hover:bg-agency-700 text-ink-primary text-sm font-semibold"
        >
          Return to Case Map
        </button>
      </div>
    );
  }

  // Handle Predict Submit
  const handlePredictSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!predictGuess.trim() || predictLoading) return;
    setPredictLoading(true);

    try {
      const res = await postPredict(caseData.id, predictGuess);
      setCaseData((prev) => {
        if (!prev || !prev.predict) return prev;
        return {
          ...prev,
          predict: {
            ...prev.predict,
            settled: res.settled,
            tries_left: res.tries_left,
            answer: res.answer || prev.predict.answer,
            explain: res.explain || prev.predict.explain,
            is_correct: res.correct
          }
        };
      });
      if (res.correct) {
        onShowToast('Correct algorithmic deduction! +50 XP', 'success');
        onRefreshState();
      } else if (res.settled) {
        onShowToast('Prediction round concluded. Inspect the explanation.', 'info');
      } else {
        onShowToast(`Incorrect. ${res.tries_left} attempts remain.`, 'error');
      }
    } catch (err: any) {
      onShowToast(err.message, 'error');
    } finally {
      setPredictLoading(false);
    }
  };

  // Handle Run Checks
  const handleRunChecks = async () => {
    if (checkLoading) return;
    setCheckLoading(true);

    const mainCode = workingFiles['mission.py'] || caseData.files['mission.py'] || '';
    const otherFiles = { ...workingFiles };
    delete otherFiles['mission.py'];

    try {
      const res = await postCheck(caseData.id, mainCode, otherFiles);
      setCheckResult(res);
      onRefreshState();

      if (res.passed) {
        onShowToast('Case Solved! Hidden tests passed.', 'success');
      } else {
        onShowToast('Hidden tests failed. Review test diagnostics.', 'error');
      }
    } catch (err: any) {
      onShowToast(err.message || 'Verification check failed', 'error');
    } finally {
      setCheckLoading(false);
    }
  };

  // Handle Hint
  const handleRequestHint = async () => {
    if (hintLoading) return;

    if (caseData.status !== 'done') {
      const confirmed = window.confirm(
        'Bureau protocol notice: Requesting hints deducts XP before solving this case. Proceed?'
      );
      if (!confirmed) return;
    }

    setHintLoading(true);
    try {
      const res = await postHint(caseData.id);
      setHintData(res);
      setCaseData((prev) => (prev ? { ...prev, hints_used: res.hint_number } : null));
      onRefreshState();
      onShowToast(`Hint #${res.hint_number} declassified`, 'info');
    } catch (err: any) {
      onShowToast(err.message, 'error');
    } finally {
      setHintLoading(false);
    }
  };

  // Handle Save Note
  const handleSaveNote = async () => {
    setIsSavingNote(true);
    try {
      await postNote(caseData.id, noteText);
      onShowToast('Field note saved to case archive.', 'success');
    } catch (err: any) {
      onShowToast(err.message, 'error');
    } finally {
      setIsSavingNote(false);
    }
  };

  return (
    <div className="space-y-6 pb-16 animate-in fade-in duration-300">
      {/* Locked Banner if previewing a future case */}
      {caseData.status === 'locked' && (
        <div className="flex items-center justify-between p-4 rounded-2xl bg-amber-500/15 border border-amber-500/40">
          <div className="flex items-center gap-3">
            <Lock className="w-5 h-5 text-amber-600 dark:text-amber-400" />
            <div>
              <div className="text-sm font-bold text-ink-primary">
                Previewing Locked Dossier
              </div>
              <div className="text-xs text-ink-secondary">
                You can inspect this briefing early, or jump to your current active case to continue progression.
              </div>
            </div>
          </div>
          <button
            onClick={() => onNavigate('#/case/current')}
            className="px-4 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-xs whitespace-nowrap"
          >
            Go to Current Case
          </button>
        </div>
      )}

      {/* 1. Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-agency-700 pb-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap mb-1">
            <span className="text-xs font-mono font-bold uppercase tracking-widest text-amber-700 dark:text-amber-400">
              {caseData.chapter_title}
            </span>
            <span className="text-ink-subtle">•</span>
            <span className="text-xs font-mono font-semibold text-ink-muted">
              CASE #{caseData.number}
            </span>
            {caseData.kind && (
              <span
                className={`text-[10px] font-mono px-2 py-0.5 rounded-full font-bold uppercase ${
                  caseData.kind === 'Bug Hunt'
                    ? 'bg-rose-500/15 text-rose-700 dark:text-rose-300 border border-rose-500/35'
                    : caseData.kind === 'Boss Case'
                    ? 'bg-purple-500/15 text-purple-700 dark:text-purple-300 border border-purple-500/35'
                    : 'bg-agency-800 text-ink-secondary border border-agency-700'
                }`}
              >
                {caseData.kind}
              </span>
            )}
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-ink-primary tracking-tight">
            CASE {caseData.number}: {caseData.title}
          </h2>
          <div className="flex flex-wrap gap-1.5 mt-2">
            {caseData.concepts.map((concept) => (
              <span
                key={concept}
                className="text-xs font-mono px-2.5 py-0.5 rounded-md bg-agency-850 text-ink-secondary border border-agency-700"
              >
                {concept}
              </span>
            ))}
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => onNavigate(`#/play/${caseData.id}`)}
            className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-amber-400 hover:bg-amber-300 text-slate-950 text-xs font-extrabold transition-colors shadow-md active:scale-95"
            title="Play this case in game mode"
          >
            <span>▶ Play mode</span>
          </button>
          <button
            onClick={handleRequestHint}
            disabled={hintLoading}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-agency-850 hover:bg-agency-800 text-amber-700 dark:text-amber-300 border border-agency-700 text-xs font-mono font-bold transition-colors shadow-sm"
          >
            <Lightbulb className="w-4 h-4 text-amber-600 dark:text-amber-400" />
            <span>
              Hint ({caseData.hints_used}/{caseData.hints_total})
            </span>
          </button>
        </div>
      </div>

      {/* Main Split Layout: Left Story / Lesson / Predict - Right Code Editor / Results */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column (5 cols on lg) */}
        <div className="lg:col-span-5 space-y-6">
          <BriefingCard caseData={caseData}
            onDone={() => setCaseData({ ...caseData, chapter_briefing_needed: false })} />
          <NeedsBanner caseData={caseData} />
          {/* 2. Story Card (Case-file note) */}
          <div className="relative rounded-2xl bg-agency-paper border border-agency-700 p-5 shadow-md">
            <div className="flex items-center gap-2 text-xs font-mono font-bold text-amber-700 dark:text-amber-400 mb-2">
              <FileText className="w-4 h-4" />
              <span>CONFIDENTIAL CASE BRIEFING</span>
            </div>
            <p className="text-ink-primary text-sm leading-relaxed whitespace-pre-line font-sans">
              {caseData.story}
            </p>
          </div>

          {/* 3. Predict Puzzle (when present) */}
          {caseData.predict && (
            <div className="rounded-2xl bg-agency-900 border border-amber-500/40 overflow-hidden shadow-md">
              <div
                onClick={() => {
                  if (caseData.predict?.settled) setPredictCollapsed(!predictCollapsed);
                }}
                className={`p-4 flex items-center justify-between bg-agency-850 border-b border-agency-700 ${
                  caseData.predict.settled ? 'cursor-pointer hover:bg-agency-800' : ''
                }`}
              >
                <div className="flex items-center gap-2 text-xs font-mono font-bold text-amber-700 dark:text-amber-400">
                  <Brain className="w-4 h-4" />
                  <span>PREDICT THE OUTPUT PUZZLE</span>
                  {caseData.predict.settled && (
                    <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-700 dark:text-emerald-300 text-[10px]">
                      SETTLED
                    </span>
                  )}
                </div>
                {!caseData.predict.settled ? (
                  <span className="text-[11px] font-mono font-semibold px-2 py-0.5 rounded bg-amber-500/15 text-amber-800 dark:text-amber-300 border border-amber-500/30">
                    {caseData.predict.tries_left} tries left
                  </span>
                ) : predictCollapsed ? (
                  <ChevronDown className="w-4 h-4 text-ink-muted" />
                ) : (
                  <ChevronUp className="w-4 h-4 text-ink-muted" />
                )}
              </div>

              {(!caseData.predict.settled || !predictCollapsed) && (
                <div className="p-5 space-y-3">
                  <p className="text-xs font-medium text-ink-secondary">{caseData.predict.prompt}</p>

                  {/* Code snippet to mentally trace */}
                  <div className="p-3 bg-agency-paper rounded-xl border border-agency-700 font-mono text-xs text-ink-primary overflow-x-auto whitespace-pre">
                    {caseData.predict.code}
                  </div>

                  {/* Predict Answer Form or Settled Display */}
                  {!caseData.predict.settled ? (
                    <form onSubmit={handlePredictSubmit} className="flex gap-2 pt-1">
                      <input
                        type="text"
                        value={predictGuess}
                        onChange={(e) => setPredictGuess(e.target.value)}
                        placeholder="e.g. ['echo']"
                        className="flex-1 px-3 py-2 bg-agency-paper border border-agency-700 rounded-xl text-xs font-mono text-ink-primary focus:outline-none focus:ring-2 focus:ring-amber-500/40"
                      />
                      <button
                        type="submit"
                        disabled={predictLoading || !predictGuess.trim()}
                        className="px-4 py-2 bg-amber-500 hover:bg-amber-400 text-slate-950 rounded-xl text-xs font-bold transition-all disabled:opacity-50"
                      >
                        {predictLoading ? 'Checking...' : 'Submit'}
                      </button>
                    </form>
                  ) : (
                    <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/35 text-xs space-y-1.5 font-mono">
                      <div className="flex items-center justify-between">
                        <span className="flex items-center gap-1.5 font-bold text-emerald-700 dark:text-emerald-400">
                          <CheckCircle2 className="w-4 h-4" />
                          <span>Answer: {caseData.predict.answer}</span>
                        </span>
                        <button
                          onClick={() => setPredictCollapsed(true)}
                          className="text-[11px] text-ink-muted hover:text-ink-primary underline"
                        >
                          Collapse summary
                        </button>
                      </div>
                      <p className="text-ink-secondary font-sans leading-relaxed">
                        {caseData.predict.explain}
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {/* 4. Lesson Card (Preserves ASCII layout) */}
          <div className="rounded-2xl bg-agency-900 border border-agency-700 overflow-hidden shadow-md">
            <button
              onClick={() => setLessonCollapsed(!lessonCollapsed)}
              className="w-full flex items-center justify-between p-4 bg-agency-850 hover:bg-agency-800 transition-colors text-left font-mono text-xs font-bold text-ink-primary border-b border-agency-700"
            >
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                <span>FORENSIC LESSON & CODING PRINCIPLES</span>
              </div>
              {lessonCollapsed ? <ChevronDown className="w-4 h-4" /> : <ChevronUp className="w-4 h-4" />}
            </button>

            {!lessonCollapsed && (
              <div className="p-4 bg-agency-paper font-mono text-xs text-ink-primary leading-relaxed overflow-x-auto whitespace-pre">
                {caseData.lesson}
              </div>
            )}
          </div>

          {/* Free help before hints */}
          <StuckPanel caseData={caseData}
            lastMessage={checkResult && !checkResult.passed ? checkResult.message : undefined} />

          {/* Active Hint Card (if opened) */}
          {hintData && (
            <div className="rounded-2xl bg-amber-500/10 border border-amber-500/40 p-4 shadow-md space-y-2">
              <div className="flex items-center justify-between text-xs font-mono font-bold text-amber-800 dark:text-amber-300">
                <span className="flex items-center gap-1.5">
                  <Lightbulb className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                  HINT #{hintData.hint_number} OF {hintData.hints_total}
                </span>
                <span className="text-ink-muted">-{hintData.xp_cost} XP</span>
              </div>

              {hintData.is_solution && (
                <div className="text-[11px] font-mono font-bold text-amber-900 dark:text-amber-200 bg-amber-500/20 p-2.5 rounded-lg border border-amber-500/40">
                  Read it, understand WHY, then close it and type it yourself.
                </div>
              )}

              <div className="font-mono text-xs text-ink-primary whitespace-pre-wrap bg-agency-paper p-3 rounded-xl border border-agency-700">
                {hintData.text}
              </div>
            </div>
          )}

          {/* 9. Detective Field Notes */}
          <div className="rounded-2xl bg-agency-900 border border-agency-700 p-4 space-y-2 shadow-md">
            <div className="flex items-center justify-between text-xs font-mono font-bold text-ink-secondary">
              <span>FIELD NOTES & REFLECTION</span>
              <button
                onClick={handleSaveNote}
                disabled={isSavingNote}
                className="flex items-center gap-1 px-2.5 py-1 rounded bg-agency-800 hover:bg-agency-700 text-amber-700 dark:text-amber-300 border border-agency-700 text-xs transition-colors"
              >
                <Save className="w-3.5 h-3.5" />
                <span>{isSavingNote ? 'Saving...' : 'Save Note'}</span>
              </button>
            </div>
            <textarea
              value={noteText}
              onChange={(e) => setNoteText(e.target.value)}
              placeholder="Explain this in your own words. Copying the lesson does nothing."
              className="w-full h-24 p-3 bg-agency-paper border border-agency-700 rounded-xl text-xs font-mono text-ink-primary placeholder:text-ink-subtle focus:outline-none focus:ring-1 focus:ring-amber-500/40 resize-none"
            />
          </div>
        </div>

        {/* Right Column: Code Editor + Result Panel (7 cols on lg) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Code Editor */}
          <div className="min-h-[460px]">
            <CodeEditor
              caseId={caseData.id}
              files={caseData.files}
              readonlyFiles={caseData.readonly_files}
              onCodeChange={(filename, code) => {
                setWorkingFiles((prev) => ({ ...prev, [filename]: code }));
              }}
              onRunChecks={handleRunChecks}
              isChecking={checkLoading}
            />
          </div>

          {/* 7. Results Diagnostics Panel */}
          {checkResult && (
            <div
              aria-live="polite"
              className={`rounded-2xl border p-5 shadow-xl transition-all duration-300 ${
                checkResult.passed
                  ? 'bg-emerald-500/10 border-emerald-500/50'
                  : 'bg-rose-500/10 border-rose-500/40'
              }`}
            >
              {checkResult.passed ? (
                /* PASS SCREEN */
                <div className="space-y-5">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                    <div className="flex items-center gap-3">
                      {/* Stamp Animation */}
                      <div className="stamp-rotate px-4 py-1.5 rounded-lg border-2 border-emerald-600 dark:border-emerald-400 text-emerald-700 dark:text-emerald-300 font-mono font-extrabold text-sm sm:text-base uppercase tracking-widest shadow-sm bg-emerald-500/15">
                        CASE SOLVED
                      </div>
                      <div>
                        <div className="text-base font-bold text-ink-primary">
                          Hidden Tests Passed!
                        </div>
                        <div className="text-xs text-ink-muted font-mono">
                          Verified across all edge suites
                        </div>
                      </div>
                    </div>

                    {checkResult.next_case_id && (
                      <button
                        onClick={() => onNavigate(`#/case/${checkResult.next_case_id}`)}
                        className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-xs sm:text-sm shadow transition-all active:scale-95"
                      >
                        <span>Next Case</span>
                        <ArrowRight className="w-4 h-4" />
                      </button>
                    )}
                  </div>

                  {/* XP breakdown (listed ONCE each) */}
                  <div className="flex flex-wrap gap-2 pt-2">
                    {checkResult.xp_solve && (
                      <div className="px-3 py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-800 dark:text-emerald-300 font-mono text-xs font-bold">
                        +{checkResult.xp_solve} Solve XP
                      </div>
                    )}
                    {checkResult.variants_earned?.map((v) => (
                      <div
                        key={v.id}
                        className="px-3 py-1 rounded-lg bg-amber-500/20 border border-amber-500/40 text-amber-800 dark:text-amber-300 font-mono text-xs font-bold flex items-center gap-1"
                      >
                        <Sparkles className="w-3.5 h-3.5" />
                        <span>
                          +{v.bonus_xp} XP ({v.label})
                        </span>
                      </div>
                    ))}
                    {checkResult.achievements?.map((ach) => (
                      <div
                        key={ach.id}
                        className="px-3 py-1 rounded-lg bg-purple-500/20 border border-purple-500/40 text-purple-800 dark:text-purple-300 font-mono text-xs font-bold flex items-center gap-1"
                      >
                        <Award className="w-3.5 h-3.5" />
                        <span>
                          +{ach.xp} XP Badge: {ach.title}
                        </span>
                      </div>
                    ))}
                  </div>

                  {/* Rank Up Moment */}
                  {checkResult.rank_up && (
                    <div className="p-4 rounded-xl bg-amber-500/20 border border-amber-500/50 text-ink-primary flex items-center gap-3">
                      <Shield className="w-8 h-8 text-amber-600 dark:text-amber-400 animate-bounce" />
                      <div>
                        <div className="text-xs font-mono uppercase font-bold text-amber-700 dark:text-amber-300">
                          PROMOTION GRANTED BY COMMISSIONER
                        </div>
                        <div className="text-sm font-bold text-ink-primary">
                          Promoted from {checkResult.rank_up.old_rank} to{' '}
                          <span className="underline decoration-amber-500">
                            {checkResult.rank_up.new_rank}
                          </span>
                          !
                        </div>
                      </div>
                    </div>
                  )}

                  {/* SAME CASE, DIFFERENT BRAIN */}
                  {checkResult.variants_remaining && checkResult.variants_remaining.length > 0 && (
                    <div className="rounded-xl bg-agency-900 border border-amber-500/40 p-4 space-y-3">
                      <div className="flex items-center gap-2 text-xs font-mono font-bold text-amber-700 dark:text-amber-400">
                        <Brain className="w-4 h-4" />
                        <span>SAME CASE, DIFFERENT BRAIN</span>
                      </div>
                      <p className="text-xs text-ink-secondary font-medium">
                        Rewrite your solution this way and run the checks again.
                      </p>
                      <div className="space-y-2">
                        {checkResult.variants_remaining.map((vr) => (
                          <div
                            key={vr.id}
                            className="p-3 rounded-lg bg-agency-850 border border-agency-700 flex flex-col sm:flex-row sm:items-center justify-between gap-2"
                          >
                            <div>
                              <div className="text-xs font-bold text-ink-primary">{vr.label}</div>
                              <div className="text-[11px] text-ink-muted font-mono mt-0.5">
                                {vr.hint}
                              </div>
                            </div>
                            <span className="text-xs font-mono font-bold text-amber-700 dark:text-amber-400 whitespace-nowrap">
                              +{vr.bonus_xp} Bonus XP
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                /* FAIL SCREEN */
                <div className="space-y-3">
                  <div className="flex items-center gap-2 text-rose-700 dark:text-rose-400 font-mono font-bold text-xs uppercase tracking-wider">
                    <AlertCircle className="w-4 h-4" />
                    <span>NOT YET — ATTEMPT #{checkResult.attempt_count}</span>
                  </div>
                  <div className="p-3.5 bg-agency-paper rounded-xl border border-rose-500/40 text-xs font-mono text-rose-800 dark:text-rose-300 leading-relaxed overflow-x-auto whitespace-pre-wrap">
                    {checkResult.message}
                  </div>
                  <p className="text-xs text-ink-secondary">
                    Carefully trace the diagnostic message above. Adjust your logic and press{' '}
                    <kbd className="px-1.5 py-0.5 rounded bg-agency-800 text-ink-primary border border-agency-700 font-mono">
                      Ctrl + Enter
                    </kbd>{' '}
                    to re-verify.
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
