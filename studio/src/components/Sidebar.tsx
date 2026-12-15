import { useEffect, useMemo, useRef, useState } from "react";
import type {
  ArtifactManifest,
  FrameMeta,
  FrameStatus,
  ProductSummary,
  SearchItem,
  SyncStatusResponse,
} from "../types";
import { StatusDot } from "./StatusPill";

export type StatusFilter = "all" | FrameStatus;

const FILTER_OPTIONS: Array<{ value: StatusFilter; label: string }> = [
  { value: "all", label: "All" },
  { value: "beta", label: "Beta" },
  { value: "planned", label: "Planned" },
  { value: "post-beta", label: "Post-beta" },
  { value: "not-for-beta", label: "Not for beta" },
  { value: "preview", label: "Preview" },
  { value: "unspecified", label: "Unspecified" },
];

const ARTIFACT_LABELS: Record<string, string> = {
  "engineer-designs": "Workspace",
  "engineer-designs-2": "Work and preferences",
  "engineering-phase-0": "Startup and recovery",
  "crew-designs": "Project Crew",
  "crew-motion": "Motion",
  "planner-designs": "Designs",
  "planner-desktop-shell": "Desktop",
  "recap-designs": "Designs",
  "recap-motion": "Motion",
  components: "Components",
  "motion-designs": "Motion",
  "platform-plan": "Plan",
};

function shortArtifactLabel(productId: string, artifactId: string): string {
  if (ARTIFACT_LABELS[artifactId]) return ARTIFACT_LABELS[artifactId];
  const stripped = artifactId.startsWith(`${productId}-`)
    ? artifactId.slice(productId.length + 1)
    : artifactId;
  return stripped
    .split("-")
    .map((w) => (w ? w[0].toUpperCase() + w.slice(1) : ""))
    .join(" ");
}

interface SidebarProps {
  collapsed?: boolean;
  products: ProductSummary[];
  selectedProductId: string | null;
  selectedArtifactId: string | null;
  selectedFrameId: string | null;
  manifest: ArtifactManifest | null;
  manifestLoading: boolean;
  searchQuery: string;
  onSearchQueryChange: (q: string) => void;
  statusFilter: StatusFilter;
  onStatusFilterChange: (s: StatusFilter) => void;
  globalSearchResults: SearchItem[];
  globalSearchTotal: number;
  globalSearchLoading: boolean;
  onSelectOverview: () => void;
  onSelectProduct: (productId: string) => void;
  onSelectArtifact: (productId: string, artifactId: string) => void;
  onSelectFrame: (productId: string, artifactId: string, frameId: string) => void;
  syncStatus?: SyncStatusResponse | null;
  syncJustFinished?: boolean;
  onTriggerSync?: () => void;
}

interface GroupedFrames {
  group: string;
  frames: FrameMeta[];
}

export function Sidebar({
  collapsed = false,
  products,
  selectedProductId,
  selectedArtifactId,
  selectedFrameId,
  manifest,
  manifestLoading,
  searchQuery,
  onSearchQueryChange,
  statusFilter,
  onStatusFilterChange,
  globalSearchResults,
  globalSearchTotal,
  globalSearchLoading,
  onSelectOverview,
  onSelectProduct,
  onSelectArtifact,
  onSelectFrame,
  syncStatus = null,
  syncJustFinished = false,
  onTriggerSync,
}: SidebarProps) {
  const searchInputRef = useRef<HTMLInputElement>(null);
  const frameButtonRefs = useRef<Map<string, HTMLButtonElement>>(new Map());
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(() => new Set());

  const activeProduct = useMemo(
    () => products.find((p) => p.id === selectedProductId) ?? null,
    [products, selectedProductId],
  );

  const totalCatalogFrames = useMemo(
    () => products.reduce((s, p) => s + p.totalFrames, 0),
    [products],
  );

  // Global "/" shortcut to focus search input when not typing in an input/textarea/select
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key !== "/" || e.metaKey || e.ctrlKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable)
      ) {
        return;
      }
      e.preventDefault();
      searchInputRef.current?.focus();
      searchInputRef.current?.select();
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const filteredGroups = useMemo<GroupedFrames[]>(() => {
    if (!manifest) return [];
    const q = searchQuery.trim().toLowerCase();
    const groupsMap = new Map<string, FrameMeta[]>();

    for (const frame of manifest.frames) {
      if (statusFilter !== "all" && frame.status !== statusFilter) continue;
      if (q) {
        const haystack = [
          frame.id,
          frame.title,
          frame.group,
          ...frame.linkedPrs,
          ...frame.passes,
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) continue;
      }
      const list = groupsMap.get(frame.group) ?? [];
      list.push(frame);
      groupsMap.set(frame.group, list);
    }

    return Array.from(groupsMap.entries()).map(([group, frames]) => ({ group, frames }));
  }, [manifest, searchQuery, statusFilter]);

  // Auto-open relevant groups when switching artifact or selecting a frame
  useEffect(() => {
    if (!manifest) {
      setExpandedGroups(new Set());
      return;
    }
    if (manifest.frames.length <= 140 || filteredGroups.length <= 8) {
      setExpandedGroups(new Set(filteredGroups.map((g) => g.group)));
      return;
    }
    const activeFrame = manifest.frames.find((f) => f.id === selectedFrameId);
    const initial = new Set<string>();
    if (activeFrame) {
      initial.add(activeFrame.group);
    } else if (filteredGroups.length > 0) {
      initial.add(filteredGroups[0].group);
    }
    setExpandedGroups(initial);
  }, [manifest?.artifact]); // eslint-disable-line react-hooks/exhaustive-deps

  // Ensure the active frame's group is expanded when selectedFrameId changes
  useEffect(() => {
    if (!manifest || !selectedFrameId) return;
    const active = manifest.frames.find((f) => f.id === selectedFrameId);
    if (!active) return;
    setExpandedGroups((prev) => {
      if (prev.has(active.group)) return prev;
      const next = new Set(prev);
      next.add(active.group);
      return next;
    });
  }, [manifest, selectedFrameId]);

  const isFiltering = searchQuery.trim().length > 0 || statusFilter !== "all";

  const visibleFrames = useMemo(() => {
    const out: FrameMeta[] = [];
    for (const g of filteredGroups) {
      if (isFiltering || expandedGroups.has(g.group)) {
        out.push(...g.frames);
      }
    }
    return out;
  }, [filteredGroups, expandedGroups, isFiltering]);

  function toggleGroup(group: string) {
    setExpandedGroups((prev) => {
      const next = new Set(prev);
      if (next.has(group)) next.delete(group);
      else next.add(group);
      return next;
    });
  }

  function handleTreeKeyDown(e: React.KeyboardEvent<HTMLDivElement>) {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    if (!selectedProductId || !selectedArtifactId || visibleFrames.length === 0) return;
    e.preventDefault();
    const idx = visibleFrames.findIndex((f) => f.id === selectedFrameId);
    let nextIdx = 0;
    if (e.key === "ArrowDown") {
      nextIdx = idx < 0 ? 0 : Math.min(idx + 1, visibleFrames.length - 1);
    } else {
      nextIdx = idx < 0 ? 0 : Math.max(idx - 1, 0);
    }
    const target = visibleFrames[nextIdx];
    if (target) {
      onSelectFrame(selectedProductId, selectedArtifactId, target.id);
      const btn = frameButtonRefs.current.get(target.id);
      btn?.focus();
      btn?.scrollIntoView({ block: "nearest" });
    }
  }

  const showGlobalResults = !selectedProductId && (isFiltering || globalSearchResults.length > 0);

  const isSyncing = syncStatus?.status === "syncing";
  const branch = syncStatus?.branch || "main";
  const shortSha = syncStatus?.shortSha;
  let syncLabel = shortSha ? `${branch} · ${shortSha}` : branch;
  if (isSyncing) {
    syncLabel = "Syncing…";
  } else if (syncStatus?.status === "offline") {
    syncLabel = shortSha ? `Offline · ${shortSha}` : "Offline";
  } else if (syncStatus?.status === "local-dirty") {
    syncLabel = shortSha ? `Local · ${shortSha}` : "Local edits";
  } else if (syncStatus?.status === "error") {
    syncLabel = shortSha ? `Error · ${shortSha}` : "Sync error";
  }

  const syncToneClass =
    syncStatus?.status === "offline" || syncStatus?.status === "local-dirty"
      ? " is-amber"
      : syncStatus?.status === "error"
        ? " is-error"
        : syncStatus?.status === "synced"
          ? " is-synced"
          : "";

  return (
    <aside
      className={collapsed ? "sidebar is-collapsed" : "sidebar"}
      aria-label="Catalog navigation"
      aria-hidden={collapsed}
    >
      <div className="sidebar-header">
        <span className="sidebar-title">Designs</span>
        <button
          type="button"
          className={!selectedProductId ? "sidebar-overview-btn is-active" : "sidebar-overview-btn"}
          onClick={onSelectOverview}
          aria-current={!selectedProductId ? "page" : undefined}
        >
          Overview
        </button>
      </div>

      <div className="sidebar-top">
        <select
          className="product-select"
          aria-label="Product line"
          value={selectedProductId ?? ""}
          onChange={(e) => {
            const val = e.target.value;
            if (!val) onSelectOverview();
            else onSelectProduct(val);
          }}
        >
          <option value="">All products (Overview) · {totalCatalogFrames.toLocaleString()}</option>
          {products.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name} ({p.totalFrames.toLocaleString()})
            </option>
          ))}
        </select>

        {activeProduct && activeProduct.artifacts.length > 1 && (
          <div className="artifact-segmented" role="tablist" aria-label="Artifacts">
            {activeProduct.artifacts.map((art) => {
              const isActive = art.id === selectedArtifactId;
              return (
                <button
                  key={art.id}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  title={`${art.id} (${art.totalFrames})`}
                  className={isActive ? "artifact-seg-btn is-active" : "artifact-seg-btn"}
                  onClick={() => onSelectArtifact(activeProduct.id, art.id)}
                >
                  {shortArtifactLabel(activeProduct.id, art.id)}
                </button>
              );
            })}
          </div>
        )}

        <div className="filter-row">
          <div className="search-box">
            <input
              ref={searchInputRef}
              type="search"
              className="search-input"
              value={searchQuery}
              onChange={(e) => onSearchQueryChange(e.target.value)}
              placeholder="Search frames…"
              aria-label="Search frames"
            />
            {searchQuery && (
              <button
                type="button"
                className="search-clear"
                onClick={() => onSearchQueryChange("")}
                aria-label="Clear search"
              >
                ×
              </button>
            )}
          </div>

          <select
            className="status-select"
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => onStatusFilterChange(e.target.value as StatusFilter)}
          >
            {FILTER_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {selectedProductId && selectedArtifactId ? (
        <div
          className="sidebar-tree"
          role="tree"
          aria-label="Frame groups"
          onKeyDown={handleTreeKeyDown}
        >
          {manifestLoading && <div className="empty-tree">Loading frames…</div>}
          {!manifestLoading && filteredGroups.length === 0 && (
            <div className="empty-tree">No matching frames.</div>
          )}
          {!manifestLoading &&
            filteredGroups.map((grp) => {
              const isOpen = isFiltering || expandedGroups.has(grp.group);
              return (
                <div key={grp.group} className="tree-group" role="treeitem" aria-expanded={isOpen}>
                  <button
                    type="button"
                    className="tree-group-header"
                    onClick={() => toggleGroup(grp.group)}
                  >
                    <span className="tree-group-left">
                      <span
                        className={isOpen ? "tree-chevron is-open" : "tree-chevron"}
                        aria-hidden="true"
                      >
                        ▸
                      </span>
                      <span className="tree-group-name" title={grp.group}>
                        {grp.group}
                      </span>
                    </span>
                    <span className="count-badge">{grp.frames.length}</span>
                  </button>

                  {isOpen && (
                    <div className="tree-group-items" role="group">
                      {grp.frames.map((frame) => {
                        const isActive = frame.id === selectedFrameId;
                        return (
                          <button
                            key={frame.id}
                            ref={(el) => {
                              if (el) frameButtonRefs.current.set(frame.id, el);
                              else frameButtonRefs.current.delete(frame.id);
                            }}
                            type="button"
                            className={isActive ? "frame-row is-active" : "frame-row"}
                            title={frame.id}
                            onClick={() =>
                              onSelectFrame(selectedProductId, selectedArtifactId, frame.id)
                            }
                          >
                            <span className="frame-row-title">{frame.title}</span>
                            <StatusDot status={frame.status} />
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
        </div>
      ) : (
        <div className="sidebar-tree">
          {showGlobalResults ? (
            <>
              <div className="tree-search-count">
                {globalSearchLoading
                  ? "Searching…"
                  : `${globalSearchTotal.toLocaleString()} match${globalSearchTotal === 1 ? "" : "es"}`}
              </div>
              <div className="tree-group-items is-flat">
                {globalSearchResults.map((item) => (
                  <button
                    key={`${item.product}/${item.artifact}/${item.id}`}
                    type="button"
                    className="frame-row"
                    title={`${item.artifact} / ${item.id}`}
                    onClick={() => onSelectFrame(item.product, item.artifact, item.id)}
                  >
                    <span className="frame-row-title">{item.title}</span>
                    <StatusDot status={item.status} />
                  </button>
                ))}
                {!globalSearchLoading && globalSearchResults.length === 0 && (
                  <div className="empty-tree">No matching frames.</div>
                )}
              </div>
            </>
          ) : (
            <div className="empty-tree">
              Select a product above or press <span className="mono">/</span> to search{" "}
              {totalCatalogFrames.toLocaleString()} frames.
            </div>
          )}
        </div>
      )}

      {syncStatus && (
        <div className="sidebar-footer" title={syncStatus.message ?? undefined}>
          <span className={`sync-badge${syncToneClass}`}>
            <span className="sync-dot" aria-hidden="true" />
            <span className="sync-label">{syncLabel}</span>
          </span>
          {onTriggerSync && (
            <button
              type="button"
              className={isSyncing ? "sync-btn is-syncing" : "sync-btn"}
              onClick={onTriggerSync}
              disabled={isSyncing}
              title={syncStatus.message ?? "Sync with GitHub main"}
              aria-label="Sync designs"
            >
              <span className="sync-icon" aria-hidden="true">
                {syncJustFinished && !isSyncing ? "✓" : "↻"}
              </span>
              <span>{syncJustFinished && !isSyncing ? "Synced" : "Sync"}</span>
            </button>
          )}
        </div>
      )}
    </aside>
  );
}
