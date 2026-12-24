import { useState } from "react";
import Canvas from "./components/Canvas";
import Editor from "./components/Editor";
import Operations from "./components/Operations";
import { clean, download, emptyMachine, parseMachine, sample } from "./services/machine";
import type { Machine } from "./types/fsm";

export default function App() {
  const [machine, setMachine] = useState<Machine>(sample);
  const [version, setVersion] = useState(0); // redraws the canvas after loading
  const [error, setError] = useState("");

  function load(m: Machine) {
    setMachine(m);
    setVersion((v) => v + 1);
    setError("");
  }

  async function openFile(file: File) {
    try {
      load(parseMachine(await file.text()));
    } catch (e) {
      setError(`Could not open ${file.name}: ${(e as Error).message}`);
    }
  }

  function save() {
    const name = machine.name.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_") || "machine";
    download(`${name}.json`, JSON.stringify(clean(machine), null, 2));
  }

  return (
    <div className="app">
      <header>
        <h1>Mealy/Moore Machine Studio</h1>
        <button onClick={() => load(emptyMachine(machine.type))}>New</button>
        <label className="button">
          Open JSON
          <input
            type="file"
            accept=".json"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) openFile(f);
              e.target.value = "";
            }}
          />
        </label>
        <button onClick={save}>Save JSON</button>
        {error && <span className="bad">{error}</span>}
      </header>
      <aside>
        <Editor machine={machine} setMachine={setMachine} />
      </aside>
      <main>
        <Canvas
          key={version}
          machine={machine}
          onConnect={(from, to) => {
            const free = machine.inputs.find(
              (i) => !machine.transitions.some((t) => t.from === from && t.input === i),
            );
            if (!machine.inputs.length) return setError("Add an input symbol first.");
            if (!free) return setError("That state already has a transition for every input.");
            setError("");
            setMachine({ ...machine, transitions: [...machine.transitions, { from, to, input: free }] });
          }}
          onMove={(id, position) =>
            setMachine({
              ...machine,
              states: machine.states.map((s) => (s.id === id ? { ...s, position } : s)),
            })
          }
        />
      </main>
      <aside className="right">
        <Operations machine={machine} load={load} />
      </aside>
    </div>
  );
}