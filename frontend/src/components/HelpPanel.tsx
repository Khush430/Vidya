import React, { useState } from 'react';
import { BookOpen, LifeBuoy, Search, AlertTriangle } from 'lucide-react';
import type { CaseData, GlossaryEntry } from '../types';
import { explainWord, postBriefed } from '../services/api';

/** Chapter briefing (shown once per chapter). */
export const BriefingCard: React.FC<{ caseData: CaseData; onDone: () => void }> = ({ caseData, onDone }) => {
  const b = caseData.briefing;
  if (!b || !caseData.chapter_briefing_needed) return null;
  const finish = async () => {
    await postBriefed(b.chapter).catch(() => undefined);
    onDone();
  };
  return (
    <section className="p-5 rounded-2xl bg-agency-paper border border-amber-500/40 shadow-md space-y-3">
      <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-amber-600 dark:text-amber-400">
        <BookOpen className="w-4 h-4" /> Chapter {b.chapter} briefing: {b.title}
        <span className="text-ink-subtle normal-case tracking-normal font-normal">({b.codename})</span>
      </div>
      {[['In plain words', b.plain], ['Real-life picture', b.picture], ['Why it matters in a data job', b.why],
        ['By the end you can', b.after]].filter(([, t]) => t).map(([title, text]) => (
        <div key={title as string}>
          <div className="text-sm font-semibold text-ink-primary">{title}</div>
          <p className="text-sm text-ink-secondary leading-relaxed">{text}</p>
        </div>
      ))}
      <button onClick={finish}
        className="mt-1 px-4 py-2 rounded-lg bg-amber-500 text-agency-950 font-semibold text-sm hover:bg-amber-400 focus:outline-none focus:ring-2 focus:ring-amber-300">
        Got it: start the case
      </button>
    </section>
  );
};

/** Missing-library banner (Chapters 8-14 need the libraries in requirements.txt). */
export const NeedsBanner: React.FC<{ caseData: CaseData }> = ({ caseData }) => {
  if (!caseData.needs_missing || caseData.needs_missing.length === 0) return null;
  return (
    <div role="alert" className="p-4 rounded-xl border border-rose-500/40 bg-rose-500/10 text-sm text-ink-secondary space-y-2">
      <div className="flex items-center gap-2 font-semibold text-rose-600 dark:text-rose-400">
        <AlertTriangle className="w-4 h-4" /> This case needs: {caseData.needs_missing.join(', ')}
      </div>
      <p>One-time setup, in the Vidya folder:</p>
      <pre className="font-mono text-xs bg-agency-950 p-3 rounded-lg overflow-x-auto">{`python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt`}</pre>
      <p>Then restart <code className="font-mono">python3 server.py</code>.</p>
    </div>
  );
};

/** Free help: what the tests said, how to get unstuck, and plain-English words. */
export const StuckPanel: React.FC<{ caseData: CaseData; lastMessage?: string | null }> = ({ caseData, lastMessage }) => {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [entry, setEntry] = useState<GlossaryEntry | null>(null);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [searched, setSearched] = useState(false);
  const message = lastMessage ?? caseData.last_fail;

  const lookUp = async (word: string) => {
    setQuery(word);
    setSearched(true);
    const r = await explainWord(word).catch(() => ({ found: false, entry: null, suggestions: [] }));
    setEntry(r.entry);
    setSuggestions(r.suggestions || []);
  };

  return (
    <section className="rounded-2xl bg-agency-900 border border-agency-700 shadow-md">
      <button onClick={() => setOpen(!open)} aria-expanded={open}
        className="w-full flex items-center justify-between p-4 text-left focus:outline-none focus:ring-2 focus:ring-emerald-400 rounded-2xl">
        <span className="flex items-center gap-2 text-sm font-bold text-ink-primary">
          <LifeBuoy className="w-4 h-4 text-emerald-600 dark:text-emerald-400" /> Stuck? <span className="font-normal text-ink-muted">(free, try this before a hint)</span>
        </span>
        <span className="text-ink-subtle text-xs">{open ? 'Hide' : 'Show'}</span>
      </button>
      {open && (
        <div className="px-4 pb-4 space-y-4 text-sm text-ink-secondary">
          <div>
            <div className="font-semibold text-ink-primary">1. What did the tests actually say?</div>
            {message
              ? <p className="mt-1 p-3 rounded-lg bg-amber-500/10 border border-amber-500/30 font-mono text-xs whitespace-pre-wrap">{message}</p>
              : <p className="mt-1 text-ink-muted">Run the checks first: the message tells you exactly what is wrong.</p>}
            <p className="mt-1 text-ink-muted">Read it slowly. The last sentence is usually the clue.</p>
          </div>
          <div>
            <div className="font-semibold text-ink-primary">2. Shrink the problem</div>
            <p>Try the tiny example from the message by hand, or run your file with a <code className="font-mono">print(...)</code> of the value you doubt, and its <code className="font-mono">type(...)</code>.</p>
          </div>
          <div>
            <div className="font-semibold text-ink-primary">3. Re-read the lesson's trap section</div>
            <p>Most stuck moments are a trap the lesson already warned about.</p>
          </div>
          {caseData.glossary && caseData.glossary.length > 0 && (
            <div>
              <div className="font-semibold text-ink-primary">4. The ideas in this case, in plain English</div>
              <ul className="mt-1 space-y-1">
                {caseData.glossary.map((g) => (
                  <li key={g.term}>
                    <button onClick={() => lookUp(g.term)} className="text-amber-600 dark:text-amber-400 font-medium hover:underline">{g.term}</button>
                    <span>: {g.simple}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <div>
            <div className="font-semibold text-ink-primary">5. Look up any word</div>
            <form onSubmit={(e) => { e.preventDefault(); if (query.trim()) lookUp(query.trim()); }} className="mt-1 flex gap-2">
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="e.g. dataframe, p-value, overfitting"
                aria-label="Word to explain"
                className="flex-1 px-3 py-2 rounded-lg bg-agency-950 border border-agency-700 text-ink-primary font-mono text-xs focus:outline-none focus:ring-2 focus:ring-amber-400" />
              <button className="px-3 py-2 rounded-lg bg-agency-800 border border-agency-600 text-ink-primary" aria-label="Explain">
                <Search className="w-4 h-4" />
              </button>
            </form>
            {entry && (
              <div className="mt-2 p-3 rounded-lg bg-agency-paper border border-agency-700 space-y-2">
                <div className="font-bold text-ink-primary uppercase tracking-wide text-xs">{entry.term} <span className="text-ink-subtle font-normal">(Chapter {entry.chapter})</span></div>
                <p>{entry.simple}</p>
                {entry.picture && <p className="italic text-ink-muted">{entry.picture}</p>}
                {entry.example && <pre className="font-mono text-xs bg-agency-950 p-2 rounded overflow-x-auto">{entry.example}</pre>}
                {entry.trap && <p className="text-rose-600 dark:text-rose-400"><b>Watch out:</b> {entry.trap}</p>}
              </div>
            )}
            {searched && !entry && (
              <p className="mt-2 text-ink-muted">
                No entry for that word.{suggestions.length > 0 && <> Did you mean: {suggestions.map((s, i) => (
                  <button key={s} onClick={() => lookUp(s)} className="text-amber-600 dark:text-amber-400 hover:underline">{s}{i < suggestions.length - 1 ? ', ' : ''}</button>
                ))}</>}
              </p>
            )}
          </div>
        </div>
      )}
    </section>
  );
};
