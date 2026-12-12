import React, { useState, useEffect } from 'react';
import { ReviewItem } from '../types';
import { getReviews, postReviewReveal, postReviewAnswer } from '../services/api';
import { HelpCircle, Check, X, Sparkles, ArrowRight } from 'lucide-react';

interface ReviewsViewProps {
  onRefreshState: () => void;
  onNavigate: (hash: string) => void;
  onShowToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

export const ReviewsView: React.FC<ReviewsViewProps> = ({
  onRefreshState,
  onNavigate,
  onShowToast
}) => {
  const [reviews, setReviews] = useState<ReviewItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isRevealing, setIsRevealing] = useState(false);
  const [revealedAnswer, setRevealedAnswer] = useState<string | null>(null);
  const [sessionHistory, setSessionHistory] = useState<
    { question: string; correct: boolean; nextDays: number }[]
  >([]);

  useEffect(() => {
    setLoading(true);
    getReviews()
      .then((data) => {
        setReviews(data);
        setLoading(false);
      })
      .catch((err) => {
        onShowToast(err.message, 'error');
        setLoading(false);
      });
  }, []);

  const currentItem = reviews[currentIndex];

  const handleReveal = async () => {
    if (!currentItem) return;
    setIsRevealing(true);
    try {
      const res = await postReviewReveal(currentItem.key);
      setRevealedAnswer(res.answer);
    } catch (err: any) {
      onShowToast(err.message, 'error');
    } finally {
      setIsRevealing(false);
    }
  };

  const handleAnswer = async (correct: boolean) => {
    if (!currentItem) return;
    try {
      const res = await postReviewAnswer(currentItem.key, correct);
      onRefreshState();
      setSessionHistory((prev) => [
        ...prev,
        {
          question: currentItem.question,
          correct,
          nextDays: res.next_interval_days
        }
      ]);

      if (correct) {
        onShowToast(`Got it! Next time in ${res.next_interval_days} days (+${res.xp_gained ?? 0} XP)`, 'success');
      } else {
        onShowToast(`Not yet — next time in ${res.next_interval_days} day`, 'info');
      }

      setRevealedAnswer(null);
      if (currentIndex < reviews.length - 1) {
        setCurrentIndex((prev) => prev + 1);
      } else {
        const remaining = await getReviews();
        setReviews(remaining);
        setCurrentIndex(0);
      }
    } catch (err: any) {
      onShowToast(err.message, 'error');
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] space-y-4">
        <div className="w-8 h-8 border-4 border-amber-500 border-t-transparent rounded-full animate-spin" />
        <p className="font-mono text-sm text-ink-muted">Loading Memory Flashcards...</p>
      </div>
    );
  }

  // Empty state or Session Summary
  if (!currentItem || reviews.length === 0) {
    return (
      <div className="max-w-xl mx-auto text-center p-8 bg-agency-900 border border-agency-700 rounded-3xl space-y-5 shadow-xl animate-in fade-in">
        <div className="w-16 h-16 rounded-full bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mx-auto">
          <Sparkles className="w-8 h-8" />
        </div>
        <h3 className="text-2xl font-bold text-ink-primary">Daily Memory Drill Cleared!</h3>
        <p className="text-sm text-ink-secondary">
          No more review questions due today. Your spaced-repetition intervals are locked in.
        </p>

        {sessionHistory.length > 0 && (
          <div className="text-left bg-agency-850 border border-agency-700 rounded-2xl p-4 space-y-2">
            <div className="text-xs font-mono font-bold text-amber-700 dark:text-amber-400 uppercase">
              SESSION SUMMARY ({sessionHistory.length} REVIEWED)
            </div>
            {sessionHistory.map((item, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between text-xs py-1.5 border-b border-agency-700/60 last:border-0"
              >
                <span className="text-ink-primary truncate max-w-[70%]">{item.question}</span>
                <span
                  className={`font-mono font-bold ${
                    item.correct
                      ? 'text-emerald-700 dark:text-emerald-400'
                      : 'text-amber-700 dark:text-amber-400'
                  }`}
                >
                  next time in {item.nextDays}d
                </span>
              </div>
            ))}
          </div>
        )}

        <button
          onClick={() => onNavigate('#/syllabus')}
          className="mt-2 inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold text-sm tracking-wide shadow"
        >
          <span>Explore Case Map</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6 pb-12 animate-in fade-in duration-300">
      <div className="flex items-center justify-between border-b border-agency-700 pb-3">
        <div>
          <h2 className="text-xl font-bold text-ink-primary flex items-center gap-2">
            <HelpCircle className="w-5 h-5 text-amber-600 dark:text-amber-400" />
            <span>Spaced-Repetition Evidence Recall</span>
          </h2>
          <div className="text-xs text-ink-muted font-mono mt-0.5">
            Card {currentIndex + 1} of {reviews.length} due
          </div>
        </div>

        <div className="px-3 py-1 rounded-full bg-agency-850 border border-agency-700 text-xs font-mono font-semibold text-amber-700 dark:text-amber-300">
          From {currentItem.case_title}
        </div>
      </div>

      {/* Flashcard Box */}
      <div className="bg-agency-900 border border-agency-700 rounded-3xl p-6 sm:p-8 shadow-xl space-y-6">
        {/* Question */}
        <div className="space-y-3">
          <div className="text-xs font-mono uppercase tracking-widest text-amber-700 dark:text-amber-400 font-bold">
            QUERY PROMPT
          </div>
          <h3 className="text-lg sm:text-xl font-semibold text-ink-primary leading-relaxed">
            {currentItem.question}
          </h3>

          {currentItem.code_snippet && (
            <div className="p-3 bg-agency-paper rounded-xl border border-agency-700 font-mono text-xs text-ink-primary overflow-x-auto whitespace-pre">
              {currentItem.code_snippet}
            </div>
          )}
        </div>

        {/* Revealed Answer Box */}
        {revealedAnswer !== null ? (
          <div className="p-5 rounded-2xl bg-emerald-500/10 border border-emerald-500/40 space-y-3 animate-in fade-in">
            <div className="text-xs font-mono font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
              <Check className="w-4 h-4" />
              <span>OFFICIAL CANONICAL ANSWER</span>
            </div>
            <div className="font-mono text-xs sm:text-sm text-ink-primary whitespace-pre-wrap leading-relaxed">
              {revealedAnswer}
            </div>
          </div>
        ) : (
          <div className="text-center py-6">
            <button
              onClick={handleReveal}
              disabled={isRevealing}
              className="px-6 py-3 rounded-2xl bg-agency-800 hover:bg-agency-700 text-amber-800 dark:text-amber-300 border border-amber-500/40 text-sm font-bold tracking-wide shadow-sm transition-all active:scale-95"
            >
              {isRevealing ? 'Declassifying Answer...' : 'Show Answer'}
            </button>
          </div>
        )}

        {/* Rating Buttons */}
        {revealedAnswer !== null && (
          <div className="flex flex-col sm:flex-row items-center justify-between gap-3 pt-3 border-t border-agency-700">
            <span className="text-xs text-ink-muted font-mono">Did you recall this correctly?</span>
            <div className="flex items-center gap-3 w-full sm:w-auto">
              <button
                onClick={() => handleAnswer(false)}
                className="flex-1 sm:flex-initial flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-xl bg-agency-800 hover:bg-rose-500/15 text-ink-secondary hover:text-rose-700 dark:hover:text-rose-300 border border-agency-700 hover:border-rose-500/40 text-xs font-bold transition-colors"
              >
                <X className="w-4 h-4 text-rose-600 dark:text-rose-400" />
                <span>Not Yet</span>
              </button>

              <button
                onClick={() => handleAnswer(true)}
                className="flex-1 sm:flex-initial flex items-center justify-center gap-1.5 px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold tracking-wide shadow-md transition-colors"
              >
                <Check className="w-4 h-4" />
                <span>Got It (+25 XP)</span>
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
