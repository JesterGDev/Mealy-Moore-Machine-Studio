import { useState } from "react";
import type { Machine, MachineType, State, Transition } from "../types/fsm";
import { nextStateId } from "../services/machine";

interface Props {
  machine: Machine;
  setMachine: (m: Machine) => void;
}

function Symbols(props: {
  title: string;
  items: string[];
  onAdd: (s: string) => void;
  onRemove: (s: string) => void;
}) {
  const [text, setText] = useState("");
  return (
    <section>
      <h3>{props.title}</h3>
      <div className="chips">
        {props.items.map((s) => (
          <button key={s} title="Remove" onClick={() => props.onRemove(s)}>
            {s} ×
          </button>
        ))}
      </div>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          const s = text.trim().replace(/\s+/g, "_");
          if (s && !props.items.includes(s)) props.onAdd(s);
          setText("");
        }}
      >
        <input value={text} onChange={(e) => setText(e.target.value)} placeholder="new symbol" />
        <button>Add</button>
      </form>
    </section>
  );
}

function Select(props: {
  value: string;
  options: { value: string; label: string }[];
  onChange: (v: string) => void;
}) {
  return (
    <select value={props.value} onChange={(e) => props.onChange(e.target.value)}>
      <option value="">—</option>
      {props.options.map((o) => (
        <option key={o.value} value={o.value}>
          {o.label}
        </option>
      ))}
    </select>
  );
}

export default function Editor({ machine: m, setMachine }: Props) {
  const update = (patch: Partial<Machine>) => setMachine({ ...m, ...patch });
  const states = m.states.map((s) => ({ value: s.id, label: s.name || s.id }));
  const inputs = m.inputs.map((s) => ({ value: s, label: s }));
  const outputs = m.outputs.map((s) => ({ value: s, label: s }));
  const moore = m.type === "moore";

  const setState = (id: string, patch: Partial<State>) =>
    update({ states: m.states.map((s) => (s.id === id ? { ...s, ...patch } : s)) });
  const setTransition = (i: number, patch: Partial<Transition>) =>
    update({ transitions: m.transitions.map((t, j) => (j === i ? { ...t, ...patch } : t)) });

  function addState() {
    const id = nextStateId(m.states);
    const n = m.states.length;
    const position = { x: 80 + (n % 3) * 220, y: 80 + Math.floor(n / 3) * 150 };
    update({
      states: [...m.states, { id, name: id, position }],
      initial_state: m.initial_state || id,
    });
  }

  function removeState(id: string) {
    const rest = m.states.filter((s) => s.id !== id);
    update({
      states: rest,
      transitions: m.transitions.filter((t) => t.from !== id && t.to !== id),
      initial_state: m.initial_state === id ? (rest[0]?.id ?? "") : m.initial_state,
    });
  }

  function addTransition() {
    const first = m.states[0].id;
    // Suggest the first (state, input) pair that is still free.
    for (const s of m.states)
      for (const input of m.inputs)
        if (!m.transitions.some((t) => t.from === s.id && t.input === input))
          return update({ transitions: [...m.transitions, { from: s.id, input, to: s.id }] });
    update({ transitions: [...m.transitions, { from: first, input: "", to: first }] });
  }

  return (
    <>
      <section>
        <h3>Machine</h3>
        <input value={m.name} onChange={(e) => update({ name: e.target.value })} />
        <div className="row">
          <label>Type</label>
          <select value={m.type} onChange={(e) => update({ type: e.target.value as MachineType })}>
            <option value="mealy">Mealy</option>
            <option value="moore">Moore</option>
          </select>
          <label>Initial</label>
          <Select value={m.initial_state} options={states} onChange={(v) => update({ initial_state: v })} />
        </div>
      </section>

      <Symbols
        title="Inputs"
        items={m.inputs}
        onAdd={(s) => update({ inputs: [...m.inputs, s] })}
        onRemove={(s) =>
          update({
            inputs: m.inputs.filter((x) => x !== s),
            transitions: m.transitions.filter((t) => t.input !== s),
          })
        }
      />
      <Symbols
        title="Outputs"
        items={m.outputs}
        onAdd={(s) => update({ outputs: [...m.outputs, s] })}
        onRemove={(s) =>
          update({
            outputs: m.outputs.filter((x) => x !== s),
            states: m.states.map((x) => (x.output === s ? { ...x, output: undefined } : x)),
            transitions: m.transitions.map((x) => (x.output === s ? { ...x, output: undefined } : x)),
          })
        }
      />

      <section>
        <h3>States</h3>
        {m.states.map((s) => (
          <div className="row" key={s.id}>
            <label>{s.id}</label>
            <input value={s.name} onChange={(e) => setState(s.id, { name: e.target.value })} />
            {moore && (
              <Select value={s.output ?? ""} options={outputs} onChange={(v) => setState(s.id, { output: v })} />
            )}
            <button title="Delete state" onClick={() => removeState(s.id)}>×</button>
          </div>
        ))}
        <button onClick={addState}>Add state</button>
      </section>

      <section>
        <h3>Transitions</h3>
        <small>from · input · to{moore ? "" : " · output"}</small>
        {m.transitions.map((t, i) => (
          <div className="row" key={i}>
            <Select value={t.from} options={states} onChange={(v) => setTransition(i, { from: v })} />
            <Select value={t.input} options={inputs} onChange={(v) => setTransition(i, { input: v })} />
            <Select value={t.to} options={states} onChange={(v) => setTransition(i, { to: v })} />
            {!moore && (
              <Select value={t.output ?? ""} options={outputs} onChange={(v) => setTransition(i, { output: v })} />
            )}
            <button
              title="Delete transition"
              onClick={() => update({ transitions: m.transitions.filter((_, j) => j !== i) })}
            >
              ×
            </button>
          </div>
        ))}
        <button onClick={addTransition} disabled={!m.states.length || !m.inputs.length}>
          Add transition
        </button>
      </section>
    </>
  );
}