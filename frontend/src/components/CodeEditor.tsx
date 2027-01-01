import React, { useState, useEffect } from 'react';
import { FileCode, Lock, RotateCcw, Copy, Check } from 'lucide-react';

interface CodeEditorProps {
  caseId: string;
  files: Record<string, string>;
  readonlyFiles?: Record<string, string>;
  onCodeChange?: (filename: string, code: string) => void;
  onRunChecks: () => void;
  isChecking: boolean;
}

export const CodeEditor: React.FC<CodeEditorProps> = ({
  caseId,
  files,
  readonlyFiles = {},
  onCodeChange,
  onRunChecks,
  isChecking
}) => {
  // Ordered tabs: mission.py first, then others, then readonly
  const fileKeys = Object.keys(files);
  const sortedFileKeys = [...fileKeys].sort((a, b) => {
    if (a === 'mission.py') return -1;
    if (b === 'mission.py') return 1;
    return a.localeCompare(b);
  });

  const readonlyKeys = Object.keys(readonlyFiles);
  const allTabs = [
    ...sortedFileKeys.map((f) => ({ name: f, readonly: false })),
    ...readonlyKeys.map((f) => ({ name: f, readonly: true }))
  ];

  const [activeTab, setActiveTab] = useState<string>(
    sortedFileKeys.includes('mission.py') ? 'mission.py' : sortedFileKeys[0] || ''
  );

  // Local storage cache for unsaved edits per case
  const storageKey = `vidya_code_${caseId}_${activeTab}`;
  const [editorContent, setEditorContent] = useState<string>('');
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const isReadonly = readonlyKeys.includes(activeTab);
    if (isReadonly) {
      setEditorContent(readonlyFiles[activeTab] || '');
    } else {
      const cached = localStorage.getItem(`vidya_code_${caseId}_${activeTab}`);
      const initial = cached !== null ? cached : files[activeTab] || '';
      setEditorContent(initial);
      if (onCodeChange) {
        onCodeChange(activeTab, initial);
      }
    }
  }, [caseId, activeTab, files, readonlyFiles]);

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const val = e.target.value;
    setEditorContent(val);
    const isReadonly = readonlyKeys.includes(activeTab);
    if (!isReadonly) {
      localStorage.setItem(storageKey, val);
      if (onCodeChange) {
        onCodeChange(activeTab, val);
      }
    }
  };

  // Keyboard navigation & indentation handling (Tab = 4 spaces, Ctrl/Cmd + Enter = Run)
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      onRunChecks();
      return;
    }

    if (e.key === 'Tab') {
      e.preventDefault();
      const textarea = e.currentTarget;
      const start = textarea.selectionStart;
      const end = textarea.selectionEnd;
      const spaces = '    ';

      const newValue = editorContent.substring(0, start) + spaces + editorContent.substring(end);
      setEditorContent(newValue);
      localStorage.setItem(storageKey, newValue);
      if (onCodeChange) {
        onCodeChange(activeTab, newValue);
      }

      // Restore cursor position
      setTimeout(() => {
        textarea.selectionStart = textarea.selectionEnd = start + 4;
      }, 0);
    }
  };

  const handleResetFile = () => {
    if (window.confirm(`Reset ${activeTab} to original mission file?`)) {
      const original = files[activeTab] || '';
      setEditorContent(original);
      localStorage.removeItem(storageKey);
      if (onCodeChange) {
        onCodeChange(activeTab, original);
      }
    }
  };

  const handleCopyCode = () => {
    navigator.clipboard.writeText(editorContent);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const isCurrentReadonly = readonlyKeys.includes(activeTab);
  const lineCount = Math.max(editorContent.split('\n').length, 14);

  return (
    <div className="flex flex-col h-full bg-agency-900 rounded-2xl border border-agency-700 overflow-hidden shadow-xl">
      {/* Tab Header Bar */}
      <div className="flex items-center justify-between bg-agency-850 border-b border-agency-700 px-2 py-1.5 select-none overflow-x-auto">
        <div className="flex items-center gap-1.5">
          {allTabs.map((tab) => {
            const isActive = tab.name === activeTab;
            return (
              <button
                key={tab.name}
                onClick={() => setActiveTab(tab.name)}
                className={`flex items-center gap-2 px-3 py-1.5 text-xs font-mono rounded-lg transition-colors focus:outline-none focus:ring-1 focus:ring-amber-500/50 ${
                  isActive
                    ? 'bg-agency-900 text-amber-700 dark:text-amber-300 font-bold border border-agency-700 shadow-sm'
                    : 'text-ink-muted hover:text-ink-primary hover:bg-agency-800/60'
                }`}
              >
                {tab.readonly ? (
                  <Lock className="w-3.5 h-3.5 text-ink-subtle" />
                ) : (
                  <FileCode className="w-3.5 h-3.5 text-amber-600 dark:text-amber-400" />
                )}
                <span>{tab.name}</span>
                {tab.readonly && (
                  <span className="text-[10px] px-1.5 py-0.2 rounded bg-agency-800 text-ink-muted border border-agency-700">
                    given: read, don't edit
                  </span>
                )}
              </button>
            );
          })}
        </div>

        {/* Tab Controls */}
        <div className="flex items-center gap-1.5 text-xs text-ink-muted">
          <button
            onClick={handleCopyCode}
            className="p-1.5 rounded hover:bg-agency-800 hover:text-ink-primary transition-colors"
            title="Copy file text"
          >
            {copied ? (
              <Check className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
            ) : (
              <Copy className="w-3.5 h-3.5" />
            )}
          </button>
          {!isCurrentReadonly && (
            <button
              onClick={handleResetFile}
              className="p-1.5 rounded hover:bg-agency-800 hover:text-amber-600 dark:hover:text-amber-300 transition-colors"
              title="Reset file to default template"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Editor Body with line numbers.
          One shared scroller: the gutter and the textarea scroll together, so the
          numbers always line up. The textarea is sized to its content (24px per
          line, matching leading-6) instead of `h-full` — `height:100%` cannot
          resolve against a min-height parent, which used to collapse the editor
          to a ~64px window showing only three lines of a 34-line mission. */}
      <div className="relative flex-1 flex overflow-auto min-h-[340px] max-h-[62vh] font-mono text-sm leading-6 bg-agency-paper">
        {/* Line Numbers */}
        <div
          aria-hidden="true"
          className="sticky left-0 z-10 w-12 shrink-0 py-3 pr-3 text-right bg-agency-850/70 text-ink-subtle select-none border-r border-agency-700 font-mono text-xs"
          style={{ height: `${lineCount * 24 + 24}px` }}
        >
          {Array.from({ length: lineCount }).map((_, i) => (
            <div key={i} className="h-6 leading-6">{i + 1}</div>
          ))}
        </div>

        {/* Text Area */}
        <div className="relative flex-1">
          <textarea
            value={editorContent}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            readOnly={isCurrentReadonly}
            spellCheck={false}
            autoCapitalize="off"
            autoComplete="off"
            aria-label={`Source code editor for ${activeTab}`}
            placeholder={
              isCurrentReadonly ? '# Read-only evidence file' : '# Write your solution here...'
            }
            style={{ height: `${lineCount * 24 + 24}px` }}
            className={`block w-full overflow-hidden p-3 font-mono text-xs sm:text-sm leading-6 bg-transparent resize-none focus:outline-none text-ink-primary selection:bg-amber-500/25 ${
              isCurrentReadonly ? 'opacity-80 text-ink-secondary cursor-default' : ''
            }`}
          />
        </div>
      </div>

      {/* Footer Run Bar */}
      <div className="flex items-center justify-between px-4 py-2.5 bg-agency-850 border-t border-agency-700">
        <div className="flex items-center gap-2 text-xs text-ink-muted font-mono">
          <span>Tab = 4 spaces</span>
          <span className="hidden sm:inline text-ink-subtle">•</span>
          <span className="hidden sm:inline">Ctrl + Enter to run</span>
        </div>

        <button
          onClick={onRunChecks}
          disabled={isChecking}
          className={`flex items-center gap-2 px-5 py-2 rounded-xl text-xs sm:text-sm font-bold tracking-wide transition-all duration-200 shadow-md ${
            isChecking
              ? 'bg-agency-700 text-ink-muted cursor-not-allowed'
              : 'bg-emerald-600 hover:bg-emerald-500 text-white shadow-emerald-950/20 active:scale-95'
          }`}
        >
          {isChecking ? (
            <>
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
              <span>Verifying Hidden Tests...</span>
            </>
          ) : (
            <>
              <span>▶ Run Checks</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
};
    