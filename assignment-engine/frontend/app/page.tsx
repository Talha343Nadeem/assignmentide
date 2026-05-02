"use client";

import { useEffect, useMemo, useRef, useState } from "react";

type TestCase = {
  input: { nums: number[]; target: number };
  expected: number[] | null;
  actual: number[] | string | null;
  passed: boolean;
};

type SubmitResponse = {
  status: "passed" | "failed" | "error";
  score: number;
  category: string;
  message: string;
  test_results: TestCase[];
  mistake_highlights?: { line: number; reason: string }[];
};

type SolutionResponse = {
  title: string;
  strategy_summary: string;
  pseudocode: string[];
  key_points: string[];
};

type CMEditor = {
  getValue: () => string;
  setValue: (v: string) => void;
  on: (ev: string, cb: (...args: unknown[]) => void) => void;
  off: (ev: string, cb: (...args: unknown[]) => void) => void;
  getCursor: () => { line: number; ch: number };
  setOption: (key: string, value: unknown) => void;
  refresh: () => void;
  showHint: (opts?: unknown) => void;
  addLineClass: (line: number, where: string, cls: string) => unknown;
  removeLineClass: (line: number, where: string, cls: string) => void;
};

declare global {
  interface Window {
    CodeMirror?: {
      fromTextArea: (el: HTMLTextAreaElement, opts: Record<string, unknown>) => CMEditor;
      hint?: { python?: unknown; anyword?: unknown };
    };
  }
}

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://127.0.0.1:8000/api/v1";
const QUIZ_SECONDS = 10 * 60;
const STARTER_CODE = `def solve(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        needed = target - x
        if needed in seen:
            return [seen[needed], i]
        seen[x] = i
    return [-1, -1]`;

export default function HomePage() {
  const [leftTab, setLeftTab] = useState<"instructions" | "hints">("instructions");
  const [editorTab, setEditorTab] = useState<"exercise" | "pseudo">("exercise");
  const [pseudoOpen, setPseudoOpen] = useState(false);
  const [bottomTab, setBottomTab] = useState<"tests" | "run" | "raw">("tests");

  const [statusBadge, setStatusBadge] = useState<{ text: string; cls: string }>({
    text: "Ready",
    cls: "badge-neutral",
  });
  const [resultPill, setResultPill] = useState<{ text: string; cls: string }>({
    text: "Pending",
    cls: "pill-neutral",
  });

  const [questionId, setQuestionId] = useState("py_q_001");
  const [questionTitle, setQuestionTitle] = useState("exercise.py");
  const [questionPrompt, setQuestionPrompt] = useState(
    'Click "Load" in the title bar to load the assignment.'
  );
  const [functionSignature, setFunctionSignature] = useState("-");
  const [constraints, setConstraints] = useState<string[]>([]);

  const [testResults, setTestResults] = useState<TestCase[]>([]);
  const [activeTestIndex, setActiveTestIndex] = useState(0);
  const [submitOutput, setSubmitOutput] = useState("Test response details will appear here.");
  const [submitRaw, setSubmitRaw] = useState("Test response payload will appear here.");
  const [questionRaw, setQuestionRaw] = useState("Question payload will appear here.");
  const [runRaw, setRunRaw] = useState("Run response will appear here.");
  const [runStatus, setRunStatus] = useState("-");
  const [runReturnValue, setRunReturnValue] = useState("-");
  const [runStdout, setRunStdout] = useState("Print output will appear here.");
  const [runError, setRunError] = useState("Runtime errors will appear here.");
  const [runNums, setRunNums] = useState("[2,7,11,15]");
  const [runTarget, setRunTarget] = useState("9");
  const [submitLoading, setSubmitLoading] = useState(false);
  const [runLoading, setRunLoading] = useState(false);

  const [hints, setHints] = useState<string[]>([]);
  const [hintsUnlocked, setHintsUnlocked] = useState(0);
  const [hintsGiven, setHintsGiven] = useState(0);
  const [wrongAttempts, setWrongAttempts] = useState(0);

  const [timerEnd, setTimerEnd] = useState<number | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(QUIZ_SECONDS);
  const [locked, setLocked] = useState(false);

  const [solution, setSolution] = useState<SolutionResponse | null>(null);

  const [cursor, setCursor] = useState<{ line: number; col: number }>({ line: 1, col: 1 });

  const editorRef = useRef<CMEditor | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const highlightedLinesRef = useRef<number[]>([]);

  const testsSummary = useMemo(() => {
    if (!testResults.length) return "No tests run yet.";
    const passed = testResults.filter((t) => t.passed).length;
    return `Failed: ${testResults.length - passed}, Passed: ${passed} of ${testResults.length} tests`;
  }, [testResults]);

  const timerText = useMemo(() => {
    const mins = String(Math.floor(Math.max(secondsLeft, 0) / 60)).padStart(2, "0");
    const secs = String(Math.max(secondsLeft, 0) % 60).padStart(2, "0");
    return `Time: ${mins}:${secs}`;
  }, [secondsLeft]);

  const timerClass = secondsLeft <= 0 ? "timer-expired" : secondsLeft <= 60 ? "timer-warning" : "";

  // Initialize CodeMirror once textarea is mounted and the global is ready
  useEffect(() => {
    if (editorTab !== "exercise") return;
    if (!textareaRef.current) return;
    if (editorRef.current) {
      editorRef.current.refresh();
      return;
    }

    let cancelled = false;

    const init = () => {
      if (cancelled || editorRef.current || !textareaRef.current) return;
      const CM = window.CodeMirror;
      if (!CM) {
        setTimeout(init, 100);
        return;
      }
      const editor = CM.fromTextArea(textareaRef.current, {
        mode: "python",
        theme: "material-darker",
        lineNumbers: true,
        indentUnit: 4,
        tabSize: 4,
        smartIndent: true,
        matchBrackets: true,
        autoCloseBrackets: true,
        styleActiveLine: true,
        viewportMargin: Infinity,
        extraKeys: {
          "Ctrl-Space": "autocomplete",
          Tab: (cm: CMEditor) => {
            cm.setOption("indentWithTabs", false);
            (cm as unknown as { execCommand: (n: string) => void }).execCommand(
              "insertSoftTab"
            );
          },
        },
        hintOptions: {
          completeSingle: false,
          hint: CM.hint?.python ?? CM.hint?.anyword,
        },
      });
      editor.setValue(STARTER_CODE);
      editor.on("cursorActivity", () => {
        const c = editor.getCursor();
        setCursor({ line: c.line + 1, col: c.ch + 1 });
      });
      editor.on("inputRead", (...args: unknown[]) => {
        const change = args[1] as { text?: string[] } | undefined;
        const last = change?.text?.[change.text.length - 1] ?? "";
        if (/^[A-Za-z_]$/.test(last)) {
          editor.showHint({
            completeSingle: false,
            hint: CM.hint?.python ?? CM.hint?.anyword,
          });
        }
      });
      editorRef.current = editor;
    };

    init();

    return () => {
      cancelled = true;
    };
  }, [editorTab]);

  // Refresh editor when its tab becomes visible again
  useEffect(() => {
    if (editorTab === "exercise" && editorRef.current) {
      setTimeout(() => editorRef.current?.refresh(), 0);
    }
  }, [editorTab]);

  // Lock editor when timer expires
  useEffect(() => {
    if (editorRef.current) {
      editorRef.current.setOption("readOnly", locked);
    }
  }, [locked]);

  useEffect(() => {
    if (!timerEnd) return;
    const t = setInterval(() => {
      const remain = Math.ceil((timerEnd - Date.now()) / 1000);
      setSecondsLeft(remain);
      if (remain <= 0) {
        setLocked(true);
        setStatusBadge({ text: "Locked", cls: "badge-error" });
      }
    }, 1000);
    return () => clearInterval(t);
  }, [timerEnd]);

  const request = async <T,>(path: string, options?: RequestInit): Promise<T> => {
    const response = await fetch(`${API_BASE}${path}`, options);
    const data = await response.json();
    if (!response.ok) throw new Error(JSON.stringify(data, null, 2));
    return data as T;
  };

  const clearHighlights = () => {
    const ed = editorRef.current;
    if (!ed) return;
    for (const ln of highlightedLinesRef.current) {
      ed.removeLineClass(ln, "background", "cm-mistake-line");
    }
    highlightedLinesRef.current = [];
  };

  const applyHighlights = (lines: number[]) => {
    const ed = editorRef.current;
    if (!ed) return;
    clearHighlights();
    for (const ln of lines) {
      const idx = Math.max(0, ln - 1);
      ed.addLineClass(idx, "background", "cm-mistake-line");
      highlightedLinesRef.current.push(idx);
    }
  };

  const resetQuiz = () => {
    setWrongAttempts(0);
    setHintsUnlocked(0);
    setHintsGiven(0);
    setHints([]);
    setLocked(false);
    setSecondsLeft(QUIZ_SECONDS);
    setTimerEnd(Date.now() + QUIZ_SECONDS * 1000);
    clearHighlights();
  };

  const loadQuestion = async () => {
    try {
      setStatusBadge({ text: "Loading", cls: "badge-neutral" });
      const data = await request<{
        question_id: string;
        title: string;
        prompt: string;
        function_signature: string;
        constraints: string[];
      }>("/question");
      setQuestionId(data.question_id);
      setQuestionTitle(data.title);
      setQuestionPrompt(data.prompt);
      setFunctionSignature(data.function_signature);
      setConstraints(data.constraints || []);
      setQuestionRaw(JSON.stringify(data, null, 2));
      setStatusBadge({ text: "Assignment Loaded", cls: "badge-success" });
      setLeftTab("instructions");
      setSolution(null);
      resetQuiz();
    } catch (error) {
      setQuestionRaw(`Error: ${(error as Error).message}`);
      setStatusBadge({ text: "Load Failed", cls: "badge-error" });
    }
  };

  const fetchHint = async () => {
    if (locked || hintsGiven >= hintsUnlocked || hintsGiven >= 3) return;
    const level = hintsGiven + 1;
    const data = await request<{ hint: string }>(`/hint?level=${level}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: "student_1", question_id: questionId }),
    });
    setHints((prev) => [...prev, `Hint ${level}: ${data.hint}`]);
    setHintsGiven((v) => v + 1);
    setStatusBadge({ text: `Hint ${level} unlocked`, cls: "badge-success" });
  };

  const onSubmit = async () => {
    if (locked) return;
    try {
      setSubmitLoading(true);
      setStatusBadge({ text: "Evaluating", cls: "badge-neutral" });
      setResultPill({ text: "Running...", cls: "pill-neutral" });
      const code = editorRef.current?.getValue() ?? STARTER_CODE;
      const data = await request<SubmitResponse>("/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: "student_1", question_id: questionId, code }),
      });
      setTestResults(data.test_results || []);
      setActiveTestIndex(0);
      setSubmitRaw(JSON.stringify(data, null, 2));
      setBottomTab("tests");
      if (data.test_results?.[0]) {
        setSubmitOutput(formatCase(data.test_results[0]));
      }
      const hl = (data.mistake_highlights ?? []).map((m) => m.line).filter((n) => Number.isFinite(n));
      applyHighlights(hl as number[]);
      if (data.status === "passed") {
        setStatusBadge({ text: "Passed", cls: "badge-success" });
        setResultPill({ text: "Success", cls: "pill-success" });
      } else {
        const nextWrong = wrongAttempts + 1;
        setWrongAttempts(nextWrong);
        setHintsUnlocked(Math.min(3, nextWrong));
        setStatusBadge({
          text: data.status === "failed" ? "Needs Improvement" : "Execution Issue",
          cls: data.status === "failed" ? "badge-fail" : "badge-error",
        });
        setResultPill({
          text: data.status === "failed" ? "Failed" : "Error",
          cls: data.status === "failed" ? "pill-fail" : "pill-error",
        });
        await fetchHint().catch(() => null);
      }
    } catch (error) {
      setSubmitOutput(`Error: ${(error as Error).message}`);
      setSubmitRaw(`Error: ${(error as Error).message}`);
      setStatusBadge({ text: "Submit Failed", cls: "badge-error" });
      setResultPill({ text: "Error", cls: "pill-error" });
    } finally {
      setSubmitLoading(false);
    }
  };

  const onRunCode = async () => {
    if (locked) return;
    try {
      setRunLoading(true);
      setBottomTab("run");
      const nums = JSON.parse(runNums);
      const target = Number.parseInt(runTarget, 10);
      const code = editorRef.current?.getValue() ?? STARTER_CODE;
      const data = await request<{
        status: string;
        returned: unknown;
        stdout: string;
        error?: string;
      }>("/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question_id: questionId, code, nums, target }),
      });
      setRunStatus(data.status);
      setRunReturnValue(data.returned === null ? "null" : JSON.stringify(data.returned));
      setRunStdout(data.stdout || "(no print output)");
      setRunError(data.error || "(no runtime errors)");
      setRunRaw(JSON.stringify(data, null, 2));
    } catch (error) {
      setRunStatus("error");
      setRunError(`Error: ${(error as Error).message}`);
      setRunRaw(`Error: ${(error as Error).message}`);
    } finally {
      setRunLoading(false);
    }
  };

  const openPseudo = async () => {
    setPseudoOpen(true);
    setEditorTab("pseudo");
    if (solution) return;
    try {
      const data = await request<SolutionResponse>("/solution", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question_id: questionId }),
      });
      setSolution(data);
    } catch {
      setSolution({
        title: "Pseudocode Explainer",
        strategy_summary: "Failed to load solution.",
        pseudocode: [],
        key_points: [],
      });
    }
  };

  const closePseudo = () => {
    setPseudoOpen(false);
    setEditorTab("exercise");
  };

  const activeCase = testResults[activeTestIndex];

  return (
    <div className="app-root">
      <header className="titlebar">
        <div className="titlebar-left">
          <i className="codicon codicon-code titlebar-brand-icon" />
          <span>Assignment Engine — {questionTitle}</span>
        </div>
        <div className="titlebar-center">
          <span className={`badge ${statusBadge.cls}`}>{statusBadge.text}</span>
        </div>
        <div className="titlebar-right">
          <button className="title-btn" onClick={loadQuestion}>
            <i className="codicon codicon-cloud-download" /> Load
          </button>
          <button className="title-btn" onClick={openPseudo}>
            <i className="codicon codicon-book" /> Solution Explainer
          </button>
        </div>
      </header>

      <div className="app-shell">
        <nav className="activity-bar">
          <button
            className={`activity-btn ${leftTab === "instructions" ? "active" : ""}`}
            title="Explorer"
            onClick={() => setLeftTab("instructions")}
          >
            <i className="codicon codicon-files" />
          </button>
          <button
            className={`activity-btn ${leftTab === "hints" ? "active" : ""}`}
            title="Hints"
            onClick={() => setLeftTab("hints")}
          >
            <i className="codicon codicon-lightbulb" />
          </button>
          <button className="activity-btn" title="Solution" onClick={openPseudo}>
            <i className="codicon codicon-book" />
          </button>
        </nav>

        <aside className="side-bar">
          <div className="side-header">{leftTab === "instructions" ? "EXPLORER" : "HINTS"}</div>
          <div className={`side-panel ${leftTab === "instructions" ? "active" : ""}`}>
            <div className="side-section">
              <div className="side-section-title">
                <i className="codicon codicon-folder-opened" /> ASSIGNMENT
              </div>
              <ul className="file-list">
                <li className={`file-item active`}>
                  <i className="codicon codicon-symbol-file file-icon-py" /> exercise.py
                </li>
                {pseudoOpen && (
                  <li className={`file-item`} onClick={openPseudo}>
                    <i className="codicon codicon-markdown" /> pseudocode.md
                  </li>
                )}
              </ul>
            </div>
            <div className="side-section">
              <div className="side-section-title">INSTRUCTIONS</div>
              <div className="instructions-body">
                <p>{questionPrompt}</p>
                <p className="small">
                  <i className="codicon codicon-symbol-method" />{" "}
                  <code>{functionSignature}</code>
                </p>
                <p className="small muted">
                  <i className="codicon codicon-tag" /> {questionId}
                </p>
                <h4>Constraints</h4>
                <ul className="constraints">
                  {constraints.length ? (
                    constraints.map((c) => <li key={c}>{c}</li>)
                  ) : (
                    <li className="muted">Load assignment to view constraints.</li>
                  )}
                </ul>
              </div>
            </div>
          </div>
          <div className={`side-panel ${leftTab === "hints" ? "active" : ""}`}>
            <div className="side-section-title">HINTS</div>
            <div className="hint-controls">
              <button
                className="primary-btn"
                onClick={fetchHint}
                disabled={locked || hintsGiven >= hintsUnlocked || hintsGiven >= 3}
              >
                <i className="codicon codicon-lightbulb" /> Get Hint
              </button>
            </div>
            <div className="hint-box">
              <div className="hint-rule">
                Hints unlock after wrong attempts: 1st wrong → hint 1, 2nd wrong → hint 2, 3rd wrong → hint 3.
              </div>
              {!hints.length ? (
                <div className="hint-empty">No hint unlocked yet.</div>
              ) : (
                <ol className="hint-list">
                  {hints.map((h, i) => (
                    <li key={i}>{h}</li>
                  ))}
                </ol>
              )}
            </div>
          </div>
        </aside>

        <section className="main-area">
          <div className="editor-shell">
            <div className="editor-tabs">
              <button
                className={`file-tab ${editorTab === "exercise" ? "active" : ""}`}
                onClick={() => setEditorTab("exercise")}
              >
                <i className="codicon codicon-symbol-file file-icon-py" /> exercise.py
              </button>
              {pseudoOpen && (
                <button
                  className={`file-tab ${editorTab === "pseudo" ? "active" : ""}`}
                  onClick={() => setEditorTab("pseudo")}
                >
                  <i className="codicon codicon-markdown" /> pseudocode.md
                  <span
                    className="tab-close-btn codicon codicon-close"
                    onClick={(e) => {
                      e.stopPropagation();
                      closePseudo();
                    }}
                  />
                </button>
              )}
              <div className="tabs-spacer" />
            </div>
            <div className="breadcrumb">
              <i className="codicon codicon-folder" />
              <span>assignment-engine</span>
              <i className="codicon codicon-chevron-right" />
              <span>frontend</span>
              <i className="codicon codicon-chevron-right" />
              <span>{editorTab === "exercise" ? "exercise.py" : "pseudocode.md"}</span>
            </div>
            <div className="editor-host">
              <div style={{ display: editorTab === "exercise" ? "block" : "none", height: "100%" }}>
                <textarea ref={textareaRef} defaultValue={STARTER_CODE} />
              </div>
              {editorTab === "pseudo" && (
                <div className="pseudo-doc">
                  <h3>{solution?.title ?? "Pseudocode Explainer"}</h3>
                  <p className="pseudo-muted">
                    {solution?.strategy_summary ?? "Open solution explainer to load content."}
                  </p>
                  <div className="pseudo-section">
                    <h4>Pseudocode</h4>
                    <ol>
                      {solution?.pseudocode?.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ol>
                  </div>
                  <div className="pseudo-section">
                    <h4>Key Points</h4>
                    <ul>
                      {solution?.key_points?.map((s) => (
                        <li key={s}>{s}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
            <div className="editor-actionbar">
              <div className="action-buttons">
                <button
                  className="primary-btn"
                  onClick={onSubmit}
                  disabled={locked || submitLoading}
                >
                  <i className="codicon codicon-beaker" />
                  {submitLoading ? "Running..." : "Run tests"}
                </button>
                <button
                  className="ghost-btn"
                  onClick={onRunCode}
                  disabled={locked || runLoading}
                >
                  <i className="codicon codicon-play" />
                  {runLoading ? "Running..." : "Run code"}
                </button>
              </div>
              <div className="editor-meta">Python · UTF-8 · LF</div>
            </div>
          </div>

          <div className="panel-shell">
            <div className="panel-tabs">
              <button
                className={`panel-tab ${bottomTab === "tests" ? "active" : ""}`}
                onClick={() => setBottomTab("tests")}
              >
                <i className="codicon codicon-checklist" /> Test Result
              </button>
              <button
                className={`panel-tab ${bottomTab === "run" ? "active" : ""}`}
                onClick={() => setBottomTab("run")}
              >
                <i className="codicon codicon-terminal" /> User Logs
              </button>
              <button
                className={`panel-tab ${bottomTab === "raw" ? "active" : ""}`}
                onClick={() => setBottomTab("raw")}
              >
                <i className="codicon codicon-code" /> Raw Payloads
              </button>
              <div className="panel-tabs-spacer" />
              <span className={`meta-chip ${timerClass}`}>{timerText}</span>
              <span className="meta-chip">
                Hints: {hintsGiven}/{hintsUnlocked}
              </span>
              <span className={`pill ${resultPill.cls}`}>{resultPill.text}</span>
            </div>
            <div className="panel-body">
              <aside className="tests-sidebar">
                <div className="side-section-title">TEST CASES</div>
                <p className="tests-summary">{testsSummary}</p>
                <ul className="tests-list">
                  {!testResults.length ? (
                    <li className="tests-empty">Run tests to see results.</li>
                  ) : (
                    testResults.map((t, i) => (
                      <li
                        key={i}
                        className={`${t.passed ? "test-pass" : "test-fail"} ${
                          activeTestIndex === i ? "active" : ""
                        }`}
                        onClick={() => {
                          setActiveTestIndex(i);
                          setSubmitOutput(formatCase(t));
                        }}
                      >
                        <span className="test-status-symbol">{t.passed ? "✓" : "✗"}</span>
                        <span>{`test_case_${i + 1}`}</span>
                      </li>
                    ))
                  )}
                </ul>
              </aside>
              <div className="panel-main">
                <div className={`panel-content ${bottomTab === "tests" ? "active" : ""}`}>
                  {!activeCase ? (
                    <div className="tab-empty">Click "Run tests" to evaluate your code.</div>
                  ) : (
                    <>
                      <p
                        className={`result-message ${activeCase.passed ? "" : "fail"}`}
                      >
                        <i
                          className={`codicon ${
                            activeCase.passed ? "codicon-pass-filled" : "codicon-error"
                          }`}
                        />
                        {activeCase.passed
                          ? "Your code passed this test"
                          : "Your code did not pass this test"}
                      </p>
                      <pre>{submitOutput || formatCase(activeCase)}</pre>
                    </>
                  )}
                </div>
                <div className={`panel-content ${bottomTab === "run" ? "active" : ""}`}>
                  <div className="run-inputs">
                    <div>
                      <label>nums (JSON)</label>
                      <input value={runNums} onChange={(e) => setRunNums(e.target.value)} />
                    </div>
                    <div>
                      <label>target</label>
                      <input value={runTarget} onChange={(e) => setRunTarget(e.target.value)} />
                    </div>
                    <div>
                      <button
                        className="primary-btn"
                        onClick={onRunCode}
                        disabled={locked || runLoading}
                      >
                        <i className="codicon codicon-play" />
                        {runLoading ? "Running..." : "Run code"}
                      </button>
                    </div>
                  </div>
                  <div className="run-grid">
                    <div className="result-chip">
                      <span>Status</span>
                      <br />
                      <strong>{runStatus}</strong>
                    </div>
                    <div className="result-chip">
                      <span>Returned</span>
                      <br />
                      <strong>{runReturnValue}</strong>
                    </div>
                  </div>
                  <label>stdout</label>
                  <pre>{runStdout}</pre>
                  <label>error</label>
                  <pre>{runError}</pre>
                </div>
                <div className={`panel-content ${bottomTab === "raw" ? "active" : ""}`}>
                  <label>Question</label>
                  <pre>{questionRaw}</pre>
                  <label>Submit</label>
                  <pre>{submitRaw}</pre>
                  <label>Run</label>
                  <pre>{runRaw}</pre>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <footer className="status-bar">
        <div className="status-left">
          <span className="status-item">
            <i className="codicon codicon-source-control" /> main
          </span>
          <span className="status-item">
            <i className="codicon codicon-error" /> 0
          </span>
          <span className="status-item">
            <i className="codicon codicon-warning" /> 0
          </span>
        </div>
        <div className="status-right">
          <span className="status-item">
            Ln {cursor.line}, Col {cursor.col}
          </span>
          <span className="status-item">Spaces: 4</span>
          <span className="status-item">UTF-8</span>
          <span className="status-item">LF</span>
          <span className="status-item">
            <i className="codicon codicon-symbol-method" /> Python
          </span>
          <span className="status-item">{locked ? "Locked" : "Connected"}</span>
        </div>
      </footer>

      <style jsx global>{`
        .cm-mistake-line {
          background: rgba(244, 71, 71, 0.18) !important;
          border-left: 2px solid #f14c4c;
        }
      `}</style>
    </div>
  );
}

function formatCase(test: TestCase): string {
  const status = test.passed ? "Passed" : "Failed";
  return [
    `Status      : ${status}`,
    "",
    "Input:",
    `  nums       : ${JSON.stringify(test.input?.nums ?? [])}`,
    `  target     : ${JSON.stringify(test.input?.target ?? "-")}`,
    "",
    "Output:",
    `  expected   : ${JSON.stringify(test.expected)}`,
    `  your result: ${JSON.stringify(test.actual)}`,
  ].join("\n");
}
