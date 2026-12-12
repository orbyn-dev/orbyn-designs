export type FrameStatus =
  | "beta"
  | "planned"
  | "post-beta"
  | "not-for-beta"
  | "preview"
  | "unspecified";

export type ThemeMode = "light" | "dark" | "dim";
export type ViewportMode = "auto" | "1280" | "640" | "320";

export type StatusBreakdown = Record<FrameStatus, number>;

export interface ArtifactSummary {
  id: string;
  title: string;
  sourceFile: string;
  artifactUrl: string | null;
  totalFrames: number;
  totalBytes: number;
  statusBreakdown: StatusBreakdown;
  groups: string[];
}

export interface ProductSummary {
  id: string;
  name: string;
  description: string;
  totalFrames: number;
  statusBreakdown: StatusBreakdown;
  artifacts: ArtifactSummary[];
}

export interface ProductsPayload {
  totalProducts: number;
  totalArtifacts: number;
  totalFrames: number;
  statusBreakdown: StatusBreakdown;
  products: ProductSummary[];
}

export interface FrameMeta {
  id: string;
  file: string;
  order: number;
  bytes: number;
  title: string;
  group: string;
  status: FrameStatus;
  description: string;
  tags: string[];
  linkedPrs: string[];
  passes: string[];
}

export interface ArtifactManifest {
  product: string;
  artifact: string;
  title: string;
  sourceFile: string;
  artifactUrl: string | null;
  totalFrames: number;
  totalBytes: number;
  frames: FrameMeta[];
}

export interface FrameDetailResponse {
  frame: FrameMeta;
  html: string;
  relativePath: string;
  artifactTitle: string;
  productName: string;
}

export interface SearchItem {
  product: string;
  artifact: string;
  id: string;
  title: string;
  group: string;
  status: FrameStatus;
  file: string;
  linkedPrs: string[];
  passes: string[];
}

export interface SearchResponse {
  total: number;
  items: SearchItem[];
}

export interface MutateFrameResponse {
  frame: FrameMeta;
  productSummary: ProductSummary | null;
  productsPayload: ProductsPayload;
}

export interface BuildResponse {
  ok: boolean;
  artifact: string;
  sourceFile: string;
  bytes: number;
  sha256: string;
}

export interface FramePatchPayload {
  title?: string;
  status?: FrameStatus;
  group?: string;
  description?: string;
  tags?: string[];
  linkedPrs?: string[];
  syncHtml?: boolean;
}

export interface CreateFramePayload {
  id: string;
  title: string;
  group: string;
  status: FrameStatus;
  description: string;
}

export type SyncStatusKind =
  | "idle"
  | "syncing"
  | "synced"
  | "offline"
  | "local-dirty"
  | "error";

export interface SyncStatusResponse {
  status: SyncStatusKind;
  repoUrl: string;
  branch: string;
  sha: string | null;
  shortSha: string | null;
  commitDate: string | null;
  lastSyncedAt: string | null;
  message: string | null;
  managedMirror: boolean;
}
