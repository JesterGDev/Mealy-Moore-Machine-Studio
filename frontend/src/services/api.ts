import type {
  CodegenResponse,
  ComposeResponse,
  ConformanceTestCase,
  ConvertResponse,
  FsmMachine,
  HealthResponse,
  MachineType,
  MinimizeResponse,
  SimulateResponse,
  TestGenerateResponse,
  TestRunResponse,
  ValidationResponse,
} from "../types/fsm";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
    ...init,
  });

  if (!response.ok) {
    let message = `HTTP ${response.status} ${response.statusText}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) {
        message = payload.detail;
      }
    } catch {
      // Ignore non-JSON error body
    }
    throw new Error(message);
  }

  return (await response.json()) as T;
}

export function getApiBaseUrl(): string {
  return API_BASE_URL;
}

export function checkHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/api/health");
}

export function validateMachine(machine: FsmMachine): Promise<ValidationResponse> {
  return requestJson<ValidationResponse>("/api/machines/validate", {
    method: "POST",
    body: JSON.stringify({ machine }),
  });
}

export function simulateMachine(
  machine: FsmMachine,
  inputs: string[],
): Promise<SimulateResponse> {
  return requestJson<SimulateResponse>("/api/machines/simulate", {
    method: "POST",
    body: JSON.stringify({ machine, inputs }),
  });
}

export function minimizeMachine(machine: FsmMachine): Promise<MinimizeResponse> {
  return requestJson<MinimizeResponse>("/api/machines/minimize", {
    method: "POST",
    body: JSON.stringify({ machine }),
  });
}

export function convertMachine(
  machine: FsmMachine,
  targetType: MachineType,
): Promise<ConvertResponse> {
  return requestJson<ConvertResponse>("/api/machines/convert", {
    method: "POST",
    body: JSON.stringify({ machine, target_type: targetType }),
  });
}

export function composeMachines(
  machineA: FsmMachine,
  machineB: FsmMachine,
): Promise<ComposeResponse> {
  return requestJson<ComposeResponse>("/api/machines/compose", {
    method: "POST",
    body: JSON.stringify({ machine_a: machineA, machine_b: machineB }),
  });
}

export function generateCode(
  machine: FsmMachine,
  language: "c" | "python",
  style?: "switch" | "table",
): Promise<CodegenResponse> {
  return requestJson<CodegenResponse>("/api/codegen", {
    method: "POST",
    body: JSON.stringify({ machine, language, style: style ?? null }),
  });
}

export function generateTests(
  machine: FsmMachine,
  method: "w" | "wp" | "random",
  options: Record<string, unknown> = {},
): Promise<TestGenerateResponse> {
  return requestJson<TestGenerateResponse>("/api/tests/generate", {
    method: "POST",
    body: JSON.stringify({ machine, method, options }),
  });
}

export function runTests(
  machine: FsmMachine,
  tests: ConformanceTestCase[],
  target: "reference" | "python" | "c_switch" | "c_table",
): Promise<TestRunResponse> {
  return requestJson<TestRunResponse>("/api/tests/run", {
    method: "POST",
    body: JSON.stringify({ machine, tests, target }),
  });
}
