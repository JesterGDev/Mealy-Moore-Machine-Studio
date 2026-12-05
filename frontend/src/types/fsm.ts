/**
 * DRAFT TypeScript types matching the shared FSM JSON schema and FastAPI contract.
 * See docs/fsm-json-schema.md and docs/api-contract.md.
 */

export type MachineType = "mealy" | "moore";

export interface StatePosition {
  x: number;
  y: number;
}

export interface FsmState {
  id: string;
  name: string;
  /** Required for Moore machines; omitted or null for Mealy machines. */
  output?: string | null;
  /** DRAFT optional canvas position for React Flow. */
  position?: StatePosition;
}

export interface FsmTransition {
  from: string;
  input: string;
  to: string;
  /** Required for Mealy machines; omitted or null for Moore machines. */
  output?: string | null;
}

export interface FsmMachine {
  version: number;
  name: string;
  type: MachineType;
  inputs: string[];
  outputs: string[];
  states: FsmState[];
  initial_state: string;
  transitions: FsmTransition[];
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
}

export interface ValidationIssue {
  code: string;
  message: string;
  location?: string | null;
}

export interface ValidationResponse {
  valid: boolean;
  is_deterministic: boolean;
  is_complete: boolean;
  errors: ValidationIssue[];
  warnings: ValidationIssue[];
}

export interface SimulateResponse {
  states: string[];
  initial_output: string | null;
  outputs: string[];
  final_state: string;
}

export interface MinimizeResponse {
  minimized_machine: FsmMachine;
  original_state_count: number;
  minimized_state_count: number;
}

export interface ConvertResponse {
  converted_machine: FsmMachine;
}

export interface ComposeResponse {
  combined_machine: FsmMachine;
}

export interface CodegenResponse {
  code: string;
  filename: string;
  warnings: string[];
}

export interface TestExpected {
  initial_output: string | null;
  outputs: string[];
}

export interface ConformanceTestCase {
  id: string;
  inputs: string[];
  expected: TestExpected;
}

export interface TestGenerateResponse {
  tests: ConformanceTestCase[];
  total_tests: number;
  warnings: string[];
}

export interface TestCaseResult {
  id: string;
  passed: boolean;
  expected: TestExpected;
  actual?: TestExpected | null;
  error?: string | null;
}

export interface TestRunResponse {
  passed: number;
  failed: number;
  results: TestCaseResult[];
}
