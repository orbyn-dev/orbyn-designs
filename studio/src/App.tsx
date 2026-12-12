import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  buildArtifactApi,
  createFrameApi,
  fetchArtifact,
  fetchFrame,
  fetchProducts,
  fetchSyncStatus,
  patchFrame,
  searchFrames,
  triggerSyncApi,
} from "./api";
import { FrameInspector } from "./components/FrameInspector";
import { NewFrameModal } from "./components/NewFrameModal";
import { OverviewDashboard } from "./components/OverviewDashboard";
import { PreviewStage } from "./components/PreviewStage";
import { Sidebar, type StatusFilter } from "./components/Sidebar";
import type {
  ArtifactManifest,
  CreateFramePayload,
  FrameDetailResponse,
  FramePatchPayload,
  ProductsPayload,
  SearchItem,
  SyncStatusResponse,
  ThemeMode,
} from "./types";

interface RouteState {
  productId: string | null;
  artifactId: string | null;
  frameId: string | null;
}

function parseHash(): RouteState {
  const raw = window.location.hash.replace(/^#\/?/, "");
  if (!raw) return { productId: null, artifactId: null, frameId: null };
  const parts = raw.split("/").filter(Boolean).map(decodeURIComponent);
  return {
    productId: parts[0] ?? null,
    artifactId: parts[1] ?? null,
    frameId: parts[2] ?? null,
  };
}

function writeHash(route: RouteState) {
  const parts = [route.productId, route.artifactId, route.frameId].filter(
    (x): x is string => Boolean(x),
  );
  const nextHash = parts.length > 0 ? `#/${parts.map(encodeURIComponent).join("/")}` : "#/";
  if (window.location.hash !== nextHash) {
    window.history.replaceState(null, "", nextHash);
  }
}

export function App() {
  const [productsPayload, setProductsPayload] = useState<ProductsPayload | null>(null);
  const [bootError, setBootError] = useState<string | null>(null);

  const initialRoute = useMemo(() => parseHash(), []);
  const [selectedProductId, setSelectedProductId] = useState<string | null>(
    initialRoute.productId,
  );
  const [selectedArtifactId, setSelectedArtifactId] = useState<string | null>(
    initialRoute.artifactId,
  );
  const [selectedFrameId, setSelectedFrameId] = useState<string | null>(
    initialRoute.frameId,
  );

  const [manifest, setManifest] = useState<ArtifactManifest | null>(null);
  const [manifestLoading, setManifestLoading] = useState(false);

  const [frameDetail, setFrameDetail] = useState<FrameDetailResponse | null>(null);
  const [frameLoading, setFrameLoading] = useState(false);
  const [frameError, setFrameError] = useState<string | null>(null);

  const [theme, setTheme] = useState<ThemeMode>("light");
  const [fit, setFit] = useState(true);
  const [showNotes, setShowNotes] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [inspectorOpen, setInspectorOpen] = useState(false);

  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [globalSearchResults, setGlobalSearchResults] = useState<SearchItem[]>([]);
  const [globalSearchTotal, setGlobalSearchTotal] = useState(0);
  const [globalSearchLoading, setGlobalSearchLoading] = useState(false);

  const [rebuilding, setRebuilding] = useState(false);
  const [buildToast, setBuildToast] = useState<{ ok: boolean; message: string } | null>(null);
  const [reloadNonce, setReloadNonce] = useState(0);
  const [newFrameOpen, setNewFrameOpen] = useState(false);

  const [syncStatus, setSyncStatus] = useState<SyncStatusResponse | null>(null);
  const [syncJustFinished, setSyncJustFinished] = useState(false);
  const lastSyncedShaRef = useRef<string | null>(null);
  const prevSyncKindRef = useRef<SyncStatusResponse["status"] | null>(null);
  const syncFinishedTimerRef = useRef<number | null>(null);
  const hasProductsRef = useRef(false);
  hasProductsRef.current = Boolean(productsPayload);

  // Sync shell data-theme
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  // Global keyboard shortcuts: Cmd+\ (sidebar), i (inspector)
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && !e.altKey && !e.shiftKey && e.key === "\\") {
        e.preventDefault();
        setSidebarOpen((o) => !o);
        return;
      }
      if (e.key === "i" && !e.metaKey && !e.ctrlKey && !e.altKey) {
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
        if (selectedProductId && selectedArtifactId) {
          e.preventDefault();
          setInspectorOpen((o) => !o);
        }
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selectedProductId, selectedArtifactId]);

  // Keep URL hash updated
  useEffect(() => {
    writeHash({
      productId: selectedProductId,
      artifactId: selectedArtifactId,
      frameId: selectedFrameId,
    });
  }, [selectedProductId, selectedArtifactId, selectedFrameId]);

  const refreshCatalogData = useCallback(async () => {
    const data = await fetchProducts();
    setProductsPayload(data);
    setBootError(null);
    if (selectedProductId && selectedArtifactId) {
      const m = await fetchArtifact(selectedProductId, selectedArtifactId);
      setManifest(m);
      const nextFrameId =
        selectedFrameId && m.frames.some((f) => f.id === selectedFrameId)
          ? selectedFrameId
          : (m.frames[0]?.id ?? null);
      if (nextFrameId !== selectedFrameId) {
        setSelectedFrameId(nextFrameId);
      } else if (nextFrameId) {
        const detail = await fetchFrame(selectedProductId, selectedArtifactId, nextFrameId);
        setFrameDetail(detail);
        setReloadNonce((n) => n + 1);
      }
    }
  }, [selectedProductId, selectedArtifactId, selectedFrameId]);

  // Initial products & sync status load
  useEffect(() => {
    let cancelled = false;

    const statusPromise = fetchSyncStatus()
      .then((status) => {
        if (!cancelled) setSyncStatus(status);
        return status;
      })
      .catch(() => null);

    fetchProducts()
      .then((data) => {
        if (!cancelled) {
          setProductsPayload(data);
          setBootError(null);
        }
      })
      .catch(async (err) => {
        const status = await statusPromise;
        if (cancelled) return;
        if (status?.status === "syncing") {
          return;
        }
        setBootError(err instanceof Error ? err.message : "Failed to load catalog products.");
      });

    return () => {
      cancelled = true;
    };
  }, []);

  // Poll /api/sync-status ONLY while status === "syncing"
  useEffect(() => {
    if (syncStatus?.status !== "syncing") return;
    let cancelled = false;
    const timer = window.setInterval(() => {
      fetchSyncStatus()
        .then((next) => {
          if (!cancelled) setSyncStatus(next);
        })
        .catch(() => {
          // Ignore transient poll errors while sync runs
        });
    }, 800);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [syncStatus?.status]);

  // React to sync settling: populate cold-boot catalog or refresh when a new SHA lands
  useEffect(() => {
    const prevKind = prevSyncKindRef.current;
    prevSyncKindRef.current = syncStatus?.status ?? null;
    if (!syncStatus || syncStatus.status === "syncing") return;

    const newSha = syncStatus.sha;
    const shaChanged = Boolean(
      newSha &&
        ((lastSyncedShaRef.current !== null && lastSyncedShaRef.current !== newSha) ||
          (prevKind === "syncing" && lastSyncedShaRef.current === null)),
    );

    if (!hasProductsRef.current) {
      if (syncStatus.status === "synced" || syncStatus.status === "idle" || syncStatus.status === "local-dirty") {
        refreshCatalogData().catch((err) => {
          setBootError(err instanceof Error ? err.message : "Failed to load catalog products.");
        });
      } else if (syncStatus.status === "offline" || syncStatus.status === "error") {
        setBootError(syncStatus.message || "Unable to sync catalog from GitHub.");
      }
    } else if (syncStatus.status === "synced" && shaChanged) {
      refreshCatalogData().catch(() => {
        // Keep current view intact if background refresh fails
      });
    }

    if (newSha) {
      lastSyncedShaRef.current = newSha;
    }
  }, [syncStatus, refreshCatalogData]);

  useEffect(() => {
    return () => {
      if (syncFinishedTimerRef.current) {
        window.clearTimeout(syncFinishedTimerRef.current);
      }
    };
  }, []);

  // Load artifact manifest whenever selectedProductId / selectedArtifactId changes
  useEffect(() => {
    if (!selectedProductId || !selectedArtifactId) {
      setManifest(null);
      return;
    }
    let cancelled = false;
    setManifestLoading(true);
    fetchArtifact(selectedProductId, selectedArtifactId)
      .then((m) => {
        if (cancelled) return;
        setManifest(m);
        setSelectedFrameId((prev) => {
          if (prev && m.frames.some((f) => f.id === prev)) return prev;
          return m.frames[0]?.id ?? null;
        });
      })
      .catch((err) => {
        if (!cancelled) {
          setFrameError(err instanceof Error ? err.message : "Failed to load artifact manifest.");
        }
      })
      .finally(() => {
        if (!cancelled) setManifestLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedProductId, selectedArtifactId]);

  // Load frame detail whenever selectedFrameId changes
  useEffect(() => {
    if (!selectedProductId || !selectedArtifactId || !selectedFrameId) {
      setFrameDetail(null);
      setFrameError(null);
      return;
    }
    let cancelled = false;
    setFrameLoading(true);
    setFrameError(null);
    fetchFrame(selectedProductId, selectedArtifactId, selectedFrameId)
      .then((detail) => {
        if (!cancelled) setFrameDetail(detail);
      })
      .catch((err) => {
        if (!cancelled) {
          setFrameError(err instanceof Error ? err.message : "Failed to load frame.");
        }
      })
      .finally(() => {
        if (!cancelled) setFrameLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedProductId, selectedArtifactId, selectedFrameId]);

  // Global search when in Overview mode
  useEffect(() => {
    if (selectedProductId) return;
    const trimmed = searchQuery.trim();
    if (!trimmed && statusFilter === "all") {
      setGlobalSearchResults([]);
      setGlobalSearchTotal(0);
      return;
    }
    let cancelled = false;
    setGlobalSearchLoading(true);
    const timer = setTimeout(() => {
      searchFrames({
        q: trimmed || undefined,
        status: statusFilter !== "all" ? statusFilter : undefined,
        limit: 120,
      })
        .then((res) => {
          if (cancelled) return;
          setGlobalSearchResults(res.items);
          setGlobalSearchTotal(res.total);
        })
        .catch(() => {
          if (!cancelled) {
            setGlobalSearchResults([]);
            setGlobalSearchTotal(0);
          }
        })
        .finally(() => {
          if (!cancelled) setGlobalSearchLoading(false);
        });
    }, 120);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [selectedProductId, searchQuery, statusFilter]);

  const handleSelectOverview = useCallback(() => {
    setSelectedProductId(null);
    setSelectedArtifactId(null);
    setSelectedFrameId(null);
    setBuildToast(null);
  }, []);

  const handleSelectProduct = useCallback(
    (productId: string) => {
      const prod = productsPayload?.products.find((p) => p.id === productId);
      const firstArtifact = prod?.artifacts[0]?.id ?? null;
      setSelectedProductId(productId);
      setSelectedArtifactId(firstArtifact);
      setSelectedFrameId(null);
      setBuildToast(null);
    },
    [productsPayload],
  );

  const handleSelectArtifact = useCallback((productId: string, artifactId: string) => {
    setSelectedProductId(productId);
    setSelectedArtifactId(artifactId);
    setSelectedFrameId(null);
    setBuildToast(null);
  }, []);

  const handleSelectFrame = useCallback(
    (productId: string, artifactId: string, frameId: string) => {
      setSelectedProductId(productId);
      setSelectedArtifactId(artifactId);
      setSelectedFrameId(frameId);
      setBuildToast(null);
    },
    [],
  );

  const availableGroups = useMemo(() => {
    if (!manifest) return [];
    const seen = new Set<string>();
    const groups: string[] = [];
    for (const f of manifest.frames) {
      if (!seen.has(f.group)) {
        seen.add(f.group);
        groups.push(f.group);
      }
    }
    return groups;
  }, [manifest]);

  const handleSaveInspector = useCallback(
    async (patch: FramePatchPayload) => {
      if (!selectedProductId || !selectedArtifactId || !selectedFrameId) return;
      const res = await patchFrame(selectedProductId, selectedArtifactId, selectedFrameId, patch);
      setProductsPayload(res.productsPayload);
      const refreshedManifest = await fetchArtifact(selectedProductId, selectedArtifactId);
      setManifest(refreshedManifest);
      const refreshedDetail = await fetchFrame(
        selectedProductId,
        selectedArtifactId,
        selectedFrameId,
      );
      setFrameDetail(refreshedDetail);
      if (patch.syncHtml) {
        setReloadNonce((n) => n + 1);
      }
    },
    [selectedProductId, selectedArtifactId, selectedFrameId],
  );

  const handleCreateFrame = useCallback(
    async (payload: CreateFramePayload) => {
      if (!selectedProductId || !selectedArtifactId) return;
      const res = await createFrameApi(selectedProductId, selectedArtifactId, payload);
      setProductsPayload(res.productsPayload);
      const refreshedManifest = await fetchArtifact(selectedProductId, selectedArtifactId);
      setManifest(refreshedManifest);
      setSelectedFrameId(res.frame.id);
    },
    [selectedProductId, selectedArtifactId],
  );

  const handleRebuildArtifact = useCallback(async () => {
    if (!selectedProductId || !selectedArtifactId) return;
    setRebuilding(true);
    setBuildToast(null);
    try {
      const res = await buildArtifactApi(selectedProductId, selectedArtifactId);
      setBuildToast({
        ok: true,
        message: `Rebuilt ${res.sourceFile} (${res.bytes.toLocaleString()} B, sha256 ${res.sha256.slice(0, 12)})`,
      });
    } catch (err) {
      setBuildToast({
        ok: false,
        message: err instanceof Error ? err.message : "Failed to rebuild artifact.",
      });
    } finally {
      setRebuilding(false);
    }
  }, [selectedProductId, selectedArtifactId]);

  const handleTriggerSync = useCallback(async () => {
    const prevSha = lastSyncedShaRef.current;
    setSyncJustFinished(false);
    setSyncStatus((prev) =>
      prev
        ? { ...prev, status: "syncing", message: "Syncing main…" }
        : {
            status: "syncing",
            repoUrl: "",
            branch: "main",
            sha: null,
            shortSha: null,
            commitDate: null,
            lastSyncedAt: null,
            message: "Syncing main…",
            managedMirror: true,
          },
    );
    try {
      const next = await triggerSyncApi();
      setSyncStatus(next);
      if (next.status === "synced") {
        if (!hasProductsRef.current || (next.sha && next.sha !== prevSha)) {
          await refreshCatalogData();
        }
        if (next.sha) {
          lastSyncedShaRef.current = next.sha;
        }
        setSyncJustFinished(true);
        if (syncFinishedTimerRef.current) {
          window.clearTimeout(syncFinishedTimerRef.current);
        }
        syncFinishedTimerRef.current = window.setTimeout(() => {
          setSyncJustFinished(false);
        }, 1800);
      }
    } catch (err) {
      setSyncStatus((prev) =>
        prev
          ? {
              ...prev,
              status: "error",
              message: err instanceof Error ? err.message : "Sync failed",
            }
          : null,
      );
    }
  }, [refreshCatalogData]);

  if (bootError && !productsPayload) {
    return (
      <div className="empty-tree" style={{ padding: 48 }}>
        <strong>Failed to start Orbyn Designs</strong>
        <p>{bootError}</p>
        <button type="button" className="tool-btn" onClick={() => void handleTriggerSync()}>
          Retry Sync
        </button>
      </div>
    );
  }

  if (!productsPayload) {
    return (
      <div className="empty-tree" style={{ padding: 48 }}>
        {syncStatus?.status === "syncing"
          ? "Syncing Orbyn Designs from GitHub…"
          : "Loading Orbyn Design Catalog…"}
      </div>
    );
  }

  const inWorkspace = Boolean(selectedProductId && selectedArtifactId);

  return (
    <div className={sidebarOpen ? "studio-shell" : "studio-shell is-sidebar-collapsed"}>
      <Sidebar
        collapsed={!sidebarOpen}
        products={productsPayload.products}
        selectedProductId={selectedProductId}
        selectedArtifactId={selectedArtifactId}
        selectedFrameId={selectedFrameId}
        manifest={manifest}
        manifestLoading={manifestLoading}
        searchQuery={searchQuery}
        onSearchQueryChange={setSearchQuery}
        statusFilter={statusFilter}
        onStatusFilterChange={setStatusFilter}
        globalSearchResults={globalSearchResults}
        globalSearchTotal={globalSearchTotal}
        globalSearchLoading={globalSearchLoading}
        onSelectOverview={handleSelectOverview}
        onSelectProduct={handleSelectProduct}
        onSelectArtifact={handleSelectArtifact}
        onSelectFrame={handleSelectFrame}
        syncStatus={syncStatus}
        syncJustFinished={syncJustFinished}
        onTriggerSync={() => void handleTriggerSync()}
      />

      {!inWorkspace ? (
        <OverviewDashboard
          productsPayload={productsPayload}
          theme={theme}
          onThemeChange={setTheme}
          sidebarOpen={sidebarOpen}
          onToggleSidebar={() => setSidebarOpen((o) => !o)}
          onSelectProduct={handleSelectProduct}
          onSelectArtifact={handleSelectArtifact}
        />
      ) : (
        <>
          <PreviewStage
            productId={selectedProductId!}
            artifactId={selectedArtifactId!}
            frameDetail={frameDetail}
            loading={frameLoading}
            error={frameError}
            theme={theme}
            onThemeChange={setTheme}
            fit={fit}
            onFitChange={setFit}
            showNotes={showNotes}
            onShowNotesChange={setShowNotes}
            sidebarOpen={sidebarOpen}
            onToggleSidebar={() => setSidebarOpen((o) => !o)}
            inspectorOpen={inspectorOpen}
            onToggleInspector={() => setInspectorOpen((o) => !o)}
            onRebuildArtifact={handleRebuildArtifact}
            rebuilding={rebuilding}
            buildToast={buildToast}
            onDismissToast={() => setBuildToast(null)}
            reloadNonce={reloadNonce}
            onOpenNewFrame={() => setNewFrameOpen(true)}
            onNavigateOverview={handleSelectOverview}
          />

          {inspectorOpen && (
            <FrameInspector
              frameDetail={frameDetail}
              availableGroups={availableGroups}
              onSave={handleSaveInspector}
              onClose={() => setInspectorOpen(false)}
            />
          )}

          <NewFrameModal
            open={newFrameOpen}
            productId={selectedProductId!}
            artifactId={selectedArtifactId!}
            availableGroups={availableGroups}
            onClose={() => setNewFrameOpen(false)}
            onCreate={handleCreateFrame}
          />
        </>
      )}
    </div>
  );
}

export default App;
