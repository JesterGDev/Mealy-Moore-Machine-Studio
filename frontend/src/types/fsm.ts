export type MachineType = "mealy" | "moore";

export interface State {
  id: string;
  name: string;
  output?: string;
  position?: { x: number; y: number };
}

export interface Transition {
  from: string;
  input: string;
  to: string;
  output?: string;
}

export interface Machine {
  version: 1;
  name: string;
  type: MachineType;
  inputs: string[];
  outputs: string[];
  states: State[];
  initial_state: string;
  transitions: Transition[];
}

export interface TestCase {
  id: string;
  inputs: string[];
  expected: { initial_output: string | null; outputs: string[] };
}