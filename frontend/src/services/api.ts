const API_BASE = (import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ?? "") + "/api";

export async function post<T = any>(path: string, body: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error("Cannot reach the backend. Start it on port 8000.");
  }
  const data = await res.json().catch(() => null);
  if (!res.ok) throw new Error(readError(data, res.status));
  return data as T;
}

// The backend sends errors as a string, {message, errors} or a validation list.
function readError(data: any, status: number): string {
  const d = data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d))
    return d.map((e) => `${e.loc?.join(".")}: ${e.msg}`).join("\n");
  if (d?.message) {
    const more = (d.errors ?? []).filter((e: string) => e !== d.message);
    return [d.message, ...more].join("\n");
  }
  return `Request failed (${status}). Is the backend running on port 8000?`;
}