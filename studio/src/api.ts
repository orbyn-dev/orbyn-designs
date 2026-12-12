import type {
  ArtifactManifest,
  BuildResponse,
  CreateFramePayload,
  FrameDetailResponse,
  FramePatchPayload,
  MutateFrameResponse,
  ProductsPayload,
  SearchResponse,
  SyncStatusResponse,
  ThemeMode,
  ViewportMode,
} from "./types";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = null;
    }
  }
  if (!res.ok) {
    const errMsg =
      data && typeof data === "object" && "error" in data && typeof (data as { error: unknown }).error === "string"
        ? (data as { error: string }).error
        : `Request failed (${res.status})`;
    throw new Error(errMsg);
  }
  return data as T;
}

export function fetchProducts(): Promise<ProductsPayload> {
  return requestJson<ProductsPayload>("/api/products");
}

export function fetchSyncStatus(): Promise<SyncStatusResponse> {
  return requestJson<SyncStatusResponse>("/api/sync-status");
}

export function triggerSyncApi(): Promise<SyncStatusResponse> {
  return requestJson<SyncStatusResponse>("/api/sync", { method: "POST" });
}

export function searchFrames(params: {
  product?: string;
  artifact?: string;
  status?: string;
  group?: string;
  q?: string;
  limit?: number;
}): Promise<SearchResponse> {
  const qs = new URLSearchParams();
  if (params.product) qs.set("product", params.product);
  if (params.artifact) qs.set("artifact", params.artifact);
  if (params.status) qs.set("status", params.status);
  if (params.group) qs.set("group", params.group);
  if (params.q) qs.set("q", params.q);
  if (params.limit !== undefined) qs.set("limit", String(params.limit));
  return requestJson<SearchResponse>(`/api/search?${qs.toString()}`);
}

export function fetchArtifact(product: string, artifact: string): Promise<ArtifactManifest> {
  return requestJson<ArtifactManifest>(
    `/api/artifacts/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}`,
  );
}

export function fetchFrame(product: string, artifact: string, id: string): Promise<FrameDetailResponse> {
  return requestJson<FrameDetailResponse>(
    `/api/frames/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}/${encodeURIComponent(id)}`,
  );
}

export function patchFrame(
  product: string,
  artifact: string,
  id: string,
  patch: FramePatchPayload,
): Promise<MutateFrameResponse> {
  return requestJson<MutateFrameResponse>(
    `/api/frames/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}/${encodeURIComponent(id)}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(patch),
    },
  );
}

export function createFrameApi(
  product: string,
  artifact: string,
  payload: CreateFramePayload,
): Promise<MutateFrameResponse> {
  return requestJson<MutateFrameResponse>(
    `/api/frames/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    },
  );
}

export function buildArtifactApi(product: string, artifact: string): Promise<BuildResponse> {
  return requestJson<BuildResponse>(
    `/api/artifacts/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}/build`,
    { method: "POST" },
  );
}

export function previewUrl(
  product: string,
  artifact: string,
  id: string,
  theme: ThemeMode,
  viewport: ViewportMode = "auto",
  fit = true,
  showNotes = false,
): string {
  const qs = new URLSearchParams({
    theme,
    viewport,
    fit: String(fit),
    showNotes: String(showNotes),
  });
  return `/api/preview/${encodeURIComponent(product)}/${encodeURIComponent(artifact)}/${encodeURIComponent(id)}?${qs.toString()}`;
}
