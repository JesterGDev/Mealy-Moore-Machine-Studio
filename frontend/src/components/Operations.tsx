import { useRef, useState, type ReactNode } from "react";
import type { Machine, TestCase } from "../types/fsm";
import { post } from "../services/api";
import { clean, download, parseMachine } from "../services/machine";

interface Props {
  machine: Machine;
  load: (m: Machine) => void;
}

export default function Operations({ machine, load }: Props) {
  const [result, setResult] = useState<ReactNode>(null);
  const [busy, setBusy] = useState(false);
  const [sequence, setSequence] = useState("coin select");
  const [language, setLanguage] = useState("c");
  const [style, setStyle] = useState("switch");
  const [method, setMethod] = useState("w");
  const [extra, setExtra] = useState(0);
  const [count, setCount] = useState(20);
  const [length, setLength] = useState(10);
  const [seed, setSeed] = useState(42);
  const [target, setTarget] = useState("reference");
  const [suite, setSuite] = useState<{ tests: TestCase[]; source: string } | null>(null);
  const second = useRef<HTMLInputElement>(null);

  const body = () => ({ machine: clean(machine) });
  const source = JSON.stringify(clean(machine).transitions) + machine.type + machine.initial_state +
    JSON.stringify(clean(machine).states.map(({ position, ...s }) => s));
  // A test suite is only valid for the machine it was generated from.
  const tests = suite?.source === source ? suite.tests : null;

  async function run(action: () => Promise<ReactNode>) {
    setBusy(true);
    setResult("Working…");
    try {
      setResult(await action());
    } catch (e) {
      setResult(<p className="bad">{(e as Error).message}</p>);
    } finally {
      setBusy(false);
    }
  }

  const list = (items: string[], cls: string) =>
    items.map((t, i) => <p key={i} className={cls}>{t}</p>);

  const openResult = (m: unknown) => (
    <button onClick={() => load(parseMachine(JSON.stringify(m)))}>Open in editor</button>
  );

  const validate = () =>
    run(async () => {
      const r = await post("/machines/validate", body());
      return (
        <>
          <p className={r.valid ? "good" : "bad"}>
            {r.valid ? "Valid" : "Invalid"} · {r.deterministic ? "deterministic" : "nondeterministic"} ·{" "}
            {r.complete ? "complete" : "incomplete"}
          </p>
          {list(r.errors, "bad")}
          {list(r.warnings, "warn")}
        </>
      );
    });

  const simulate = () =>
    run(async () => {
      const inputs = sequence.split(/[\s,]+/).filter(Boolean);
      const r = await post("/machines/simulate", { ...body(), inputs });
      const name = (id: string) => machine.states.find((s) => s.id === id)?.name ?? id;
      return (
        <>
          {r.initial_output !== null && <p>Initial output: <b>{r.initial_output}</b></p>}
          <table>
            <thead><tr><th>Input</th><th>State reached</th><th>Output</th></tr></thead>
            <tbody>
              {inputs.map((x, i) => (
                <tr key={i}><td>{x}</td><td>{name(r.states[i + 1])}</td><td>{r.outputs[i]}</td></tr>
              ))}
            </tbody>
          </table>
          <p>Final state: <b>{name(r.final_state)}</b></p>
        </>
      );
    });

  const minimize = () =>
    run(async () => {
      const r = await post("/machines/minimize", body());
      return (
        <>
          <p className="good">States: {r.original_state_count} → {r.minimized_state_count}</p>
          {openResult(r.machine)}
        </>
      );
    });

  const convert = () =>
    run(async () => {
      const to = machine.type === "mealy" ? "moore" : "mealy";
      const r = await post("/machines/convert", { ...body(), target_type: to });
      return (
        <>
          <p className="good">Converted to {to}.</p>
          {openResult(r.converted_machine)}
        </>
      );
    });

  const compose = (file: File) =>
    run(async () => {
      const other = parseMachine(await file.text());
      const r = await post("/machines/compose", { machine_a: clean(machine), machine_b: clean(other) });
      return (
        <>
          <p className="good">Composed with {other.name}.</p>
          {openResult(r.combined_machine)}
        </>
      );
    });

  const generateCode = () =>
    run(async () => {
      const request = language === "c" ? { ...body(), language, style } : { ...body(), language };
      const r = await post("/codegen", request);
      return (
        <>
          {list(r.warnings ?? [], "warn")}
          <button onClick={() => download(r.filename, r.code)}>Download {r.filename}</button>
          <pre>{r.code}</pre>
        </>
      );
    });

  const generateTests = () =>
    run(async () => {
      const options = method === "random"
        ? { num_tests: count, max_length: length, seed }
        : { extra_states: extra };
      setSuite(null);
      const r = await post("/tests/generate", { ...body(), method, options });
      setSuite({ tests: r.tests, source });
      return (
        <>
          <p className="good">{r.total_tests} tests generated.</p>
          {list(r.warnings ?? [], "warn")}
          <pre>
            {r.tests
              .map((t: TestCase) => {
                const init = t.expected.initial_output !== null ? `(${t.expected.initial_output}) ` : "";
                return `${t.id}: ${t.inputs.join(" ")} → ${init}${t.expected.outputs.join(" ")}`;
              })
              .join("\n")}
          </pre>
        </>
      );
    });

  const runTests = () =>
    run(async () => {
      const r = await post("/tests/run", { ...body(), tests, target });
      return (
        <>
          <p className={r.failed ? "bad" : "good"}>{r.passed} passed, {r.failed} failed</p>
          <table>
            <thead><tr><th>Test</th><th>Result</th><th>Details</th></tr></thead>
            <tbody>
              {r.results.map((t: any) => (
                <tr key={t.id}>
                  <td>{t.id}</td>
                  <td className={t.passed ? "good" : "bad"}>{t.passed ? "pass" : "fail"}</td>
                  <td>
                    {t.error ??
                      (t.passed
                        ? ""
                        : `got ${
                            t.actual?.initial_output !== t.expected?.initial_output
                              ? `initial=${t.actual?.initial_output ?? "null"}, `
                              : ""
                          }${t.actual?.outputs.join(" ") ?? ""}`)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      );
    });

  const num = (label: string, value: number, set: (n: number) => void) => (
    <>
      <label>{label}</label>
      <input type="number" min={0} value={value} onChange={(e) => set(Number(e.target.value))} />
    </>
  );

  return (
    <>
      <section>
        <h3>Check and simulate</h3>
        <button disabled={busy} onClick={validate}>Validate</button>
        <div className="row">
          <input value={sequence} onChange={(e) => setSequence(e.target.value)} placeholder="inputs, e.g. coin select" />
          <button disabled={busy} onClick={simulate}>Simulate</button>
        </div>
      </section>

      <section>
        <h3>Transform</h3>
        <div className="row">
          <button disabled={busy} onClick={minimize}>Minimize</button>
          <button disabled={busy} onClick={convert}>
            Convert to {machine.type === "mealy" ? "Moore" : "Mealy"}
          </button>
          <button disabled={busy} onClick={() => second.current?.click()}>Compose with file…</button>
          <input
            ref={second}
            type="file"
            accept=".json"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) compose(f);
              e.target.value = "";
            }}
          />
        </div>
      </section>

      <section>
        <h3>Code generation</h3>
        <div className="row">
          <select value={language} onChange={(e) => setLanguage(e.target.value)}>
            <option value="c">C</option>
            <option value="python">Python</option>
          </select>
          {language === "c" && (
            <select value={style} onChange={(e) => setStyle(e.target.value)}>
              <option value="switch">switch</option>
              <option value="table">table</option>
            </select>
          )}
          <button disabled={busy} onClick={generateCode}>Generate</button>
        </div>
      </section>

      <section>
        <h3>Conformance testing</h3>
        <div className="row">
          <select value={method} onChange={(e) => setMethod(e.target.value)}>
            <option value="w">W-method</option>
            <option value="wp">Wp-method</option>
            <option value="random">Random</option>
          </select>
          {method === "random" ? (
            <>
              {num("Tests", count, setCount)}
              {num("Max length", length, setLength)}
              {num("Seed", seed, setSeed)}
            </>
          ) : (
            num("Extra states", extra, setExtra)
          )}
          <button disabled={busy} onClick={generateTests}>Generate tests</button>
        </div>
        <div className="row">
          <select value={target} onChange={(e) => setTarget(e.target.value)}>
            <option value="reference">Reference</option>
            <option value="python">Python</option>
            <option value="c_switch">C switch</option>
            <option value="c_table">C table</option>
          </select>
          <button disabled={busy || !tests} onClick={runTests}>Run tests</button>
          {!tests && <small>Generate tests first.</small>}
        </div>
      </section>

      <section className="result">
        <h3>Result</h3>
        {result ?? <small>Results appear here.</small>}
      </section>
    </>
  );
}