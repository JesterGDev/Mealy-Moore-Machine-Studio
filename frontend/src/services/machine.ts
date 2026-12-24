import type { Machine, MachineType, State } from "../types/fsm";

export const sample: Machine = {
  version: 1,
  name: "Simple Vending Machine",
  type: "mealy",
  inputs: ["coin", "select"],
  outputs: ["wait", "ready", "dispense"],
  states: [
    { id: "S0", name: "Empty", position: { x: 80, y: 180 } },
    { id: "S1", name: "Has Credit", position: { x: 420, y: 180 } },
  ],
  initial_state: "S0",
  transitions: [
    { from: "S0", input: "coin", to: "S1", output: "ready" },
    { from: "S0", input: "select", to: "S0", output: "wait" },
    { from: "S1", input: "coin", to: "S1", output: "ready" },
    { from: "S1", input: "select", to: "S0", output: "dispense" },
  ],
};

export function emptyMachine(type: MachineType): Machine {
  return {
    version: 1,
    name: "Untitled Machine",
    type,
    inputs: [],
    outputs: [],
    states: [],
    initial_state: "",
    transitions: [],
  };
}

// States without saved coordinates are placed on a circle.
export function withPositions(states: State[]): State[] {
  const radius = Math.max(180, states.length * 45);
  return states.map((s, i) => {
    const angle = (2 * Math.PI * i) / states.length - Math.PI;
    return {
      ...s,
      name: s.name ?? s.id,
      position: s.position ?? {
        x: Math.round(radius + radius * Math.cos(angle)),
        y: Math.round(radius + radius * Math.sin(angle)),
      },
    };
  });
}

// Put outputs only where the machine type allows them (shared JSON format).
export function clean(m: Machine): Machine {
  const moore = m.type === "moore";
  return {
    ...m,
    states: m.states.map(({ output, ...s }) =>
      moore && output ? { ...s, output } : s,
    ),
    transitions: m.transitions.map(({ output, ...t }) =>
      !moore && output ? { ...t, output } : t,
    ),
  };
}

export function parseMachine(text: string): Machine {
  const d = JSON.parse(text);
  const ok =
    d &&
    (d.type === "mealy" || d.type === "moore") &&
    [d.inputs, d.outputs, d.states, d.transitions].every(Array.isArray);
  if (!ok) throw new Error("This file is not a machine in the shared format.");
  return {
    version: 1,
    name: d.name ?? "Untitled Machine",
    type: d.type,
    inputs: d.inputs,
    outputs: d.outputs,
    states: withPositions(d.states),
    initial_state: d.initial_state ?? "",
    transitions: d.transitions,
  };
}

export function nextStateId(states: State[]): string {
  let n = 0;
  while (states.some((s) => s.id === `S${n}`)) n++;
  return `S${n}`;
}

export function download(filename: string, text: string) {
  const url = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}