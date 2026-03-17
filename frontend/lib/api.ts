import type {
  QueryRequest,
  QueryResponse,
  TextIngestRequest,
  IngestResponse,
  IngestedFilesResponse,
  HealthResponse,
  SourceReference,
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function queryRag(request: QueryRequest): Promise<QueryResponse> {
  const res = await fetch(`${API_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  return handleResponse<QueryResponse>(res);
}

export async function queryRagStream(
  request: QueryRequest,
  onToken: (token: string) => void,
  onSources: (sources: SourceReference[]) => void,
  onDone: () => void,
  onError: (err: Error) => void
): Promise<void> {
  try {
    const res = await fetch(`${API_URL}/query/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!res.ok) {
      const error = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(error.detail || `HTTP ${res.status}`);
    }
    const reader = res.body!.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const payload = line.slice(6).trim();
        if (payload === "[DONE]") {
          onDone();
          return;
        }
        try {
          const parsed = JSON.parse(payload);
          if (parsed.content !== undefined) {
            onToken(parsed.content);
          } else if (parsed.sources !== undefined) {
            onSources(parsed.sources as SourceReference[]);
          }
        } catch {
          // ignore malformed lines
        }
      }
    }
    onDone();
  } catch (err) {
    onError(err instanceof Error ? err : new Error(String(err)));
  }
}

export async function ingestText(request: TextIngestRequest): Promise<IngestResponse> {
  const res = await fetch(`${API_URL}/ingest/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  return handleResponse<IngestResponse>(res);
}

export async function ingestFile(
  endpoint: "pdf" | "audio" | "video",
  file: File
): Promise<IngestResponse> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/ingest/${endpoint}`, {
    method: "POST",
    body: form,
  });
  return handleResponse<IngestResponse>(res);
}

export async function ingestImages(files: File[]): Promise<IngestResponse> {
  const form = new FormData();
  for (const f of files) form.append("files", f);
  const res = await fetch(`${API_URL}/ingest/image`, {
    method: "POST",
    body: form,
  });
  return handleResponse<IngestResponse>(res);
}

export async function getIngestedFiles(): Promise<IngestedFilesResponse> {
  const res = await fetch(`${API_URL}/ingested`);
  return handleResponse<IngestedFilesResponse>(res);
}

export async function healthCheck(): Promise<HealthResponse> {
  const res = await fetch(`${API_URL}/health`);
  return handleResponse<HealthResponse>(res);
}
