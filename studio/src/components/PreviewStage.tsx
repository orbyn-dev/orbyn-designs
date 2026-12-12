import { useEffect, useMemo, useRef, useState } from "react";
import { previewUrl } from "../api";
import type { FrameDetailResponse, ThemeMode } from "../types";
import { StatusPill } from "./StatusPill";

export type StageViewMode = "preview" | "source";

interface PreviewStageProps {
  productId: string;
  artifactId: string;
  frameDetail: FrameDetailResponse | null;
  loading: boolean;
  error: string | null;
  theme: ThemeMode;
  onThemeChange: (theme: ThemeMode) => void;
  fit: boolean;
  onFitChange: (fit: boolean) => void;
  showNotes: boolean;
  onShowNotesChange: (show: boolean) => void;
  sidebarOpen: boolean;
  onToggleSidebar: () => void;
  inspectorOpen: boolean;
  onToggleInspector: () => void;
  onRebuildArtifact: () => Promise<void>;
  rebuilding: boolean;
  buildToast: { ok: boolean; message: string } | null;
  onDismissToast: () => void;
  reloadNonce: number;
  onOpenNewFrame: () => void;
  onNavigateOverview: () => void;
}

export function SidebarToggleIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true">
      <rect x="1.5" y="2.5" width="13" height="11" rx="2" stroke="currentColor" strokeWidth="1.3" />
      <line x1="6" y1="2.5" x2="6" y2="13.5" stroke="currentColor" strokeWidth="1.3" />
    </svg>
  );
}

export function PreviewStage({
  productId,
  artifactId,
  frameDetail,
  loading,
  error,
  theme,
  onThemeChange,
  fit,
  onFitChange,
  showNotes,
  onShowNotesChange,
  sidebarOpen,
  onToggleSidebar,
  inspectorOpen,
  onToggleInspector,
  onRebuildArtifact,
  rebuilding,
  buildToast,
  onDismissToast,
  reloadNonce,
  onOpenNewFrame,
  onNavigateOverview,
}: PreviewStageProps) {
  const [viewMode, setViewMode] = useState<StageViewMode>("preview");
  const [copiedId, setCopiedId] = useState(false);
  const [copiedPath, setCopiedPath] = useState(false);
  const [copiedHtml, setCopiedHtml] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  const iframeRef = useRef<HTMLIFrameElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);

  const latestThemeRef = useRef<ThemeMode>(theme);
  latestThemeRef.current = theme;
  const latestFitRef = useRef<boolean>(fit);
  latestFitRef.current = fit;
  const latestShowNotesRef = useRef<boolean>(showNotes);
  latestShowNotesRef.current = showNotes;

  const frameId = frameDetail?.frame.id ?? null;

  // Capture theme/fit/showNotes only when the preview src key changes so toggling them uses postMessage with zero reload
  const iframeSrc = useMemo(() => {
    if (!frameId) return "";
    return previewUrl(
      productId,
      artifactId,
      frameId,
      latestThemeRef.current,
      "auto",
      latestFitRef.current,
      latestShowNotesRef.current,
    );
  }, [productId, artifactId, frameId, reloadNonce]);

  useEffect(() => {
    const win = iframeRef.current?.contentWindow;
    if (win) {
      win.postMessage({ type: "orbyn-theme", theme }, "*");
    }
  }, [theme]);

  useEffect(() => {
    const win = iframeRef.current?.contentWindow;
    if (win) {
      win.postMessage({ type: "orbyn-preview-opts", fit, showNotes }, "*");
    }
  }, [fit, showNotes]);

  // Close overflow menu on outside click or Escape
  useEffect(() => {
    if (!menuOpen) return;
    function onPointerDown(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setMenuOpen(false);
      }
    }
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") setMenuOpen(false);
    }
    window.addEventListener("mousedown", onPointerDown);
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("mousedown", onPointerDown);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [menuOpen]);

  function handleIframeLoad() {
    const win = iframeRef.current?.contentWindow;
    if (win) {
      win.postMessage({ type: "orbyn-theme", theme: latestThemeRef.current }, "*");
      win.postMessage(
        {
          type: "orbyn-preview-opts",
          fit: latestFitRef.current,
          showNotes: latestShowNotesRef.current,
        },
        "*",
      );
    }
  }

  async function copyText(text: string, which: "id" | "path" | "html") {
    try {
      await navigator.clipboard.writeText(text);
      if (which === "id") {
        setCopiedId(true);
        setTimeout(() => setCopiedId(false), 1400);
      } else if (which === "path") {
        setCopiedPath(true);
        setTimeout(() => setCopiedPath(false), 1400);
      } else {
        setCopiedHtml(true);
        setTimeout(() => setCopiedHtml(false), 1400);
      }
    } catch {
      // Clipboard fallback ignored if blocked
    }
  }

  return (
    <div className="center-stage">
      <header className="stage-toolbar">
        <div className="toolbar-left">
          <button
            type="button"
            className={sidebarOpen ? "icon-btn is-active" : "icon-btn"}
            onClick={onToggleSidebar}
            title="Toggle sidebar (⌘\)"
            aria-label="Toggle sidebar"
            aria-pressed={sidebarOpen}
          >
            <SidebarToggleIcon />
          </button>

          {frameDetail ? (
            <>
              <span className="toolbar-frame-title" title={frameDetail.frame.title}>
                {frameDetail.frame.title}
              </span>
              <StatusPill status={frameDetail.frame.status} compact />
              <button
                type="button"
                className="id-chip"
                title={`Copy ID: ${frameDetail.frame.id}`}
                onClick={() => void copyText(frameDetail.frame.id, "id")}
              >
                {copiedId ? "Copied" : frameDetail.frame.id}
              </button>
            </>
          ) : (
            <span className="toolbar-frame-title is-muted">{artifactId}</span>
          )}
        </div>

        <div className="toolbar-center">
          <div className="segmented" role="group" aria-label="Theme">
            {(["light", "dark", "dim"] as ThemeMode[]).map((t) => (
              <button
                key={t}
                type="button"
                className={theme === t ? "seg-btn is-active" : "seg-btn"}
                onClick={() => onThemeChange(t)}
              >
                {t[0].toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>

          <div className="segmented" role="group" aria-label="Zoom">
            <button
              type="button"
              className={fit ? "seg-btn is-active" : "seg-btn"}
              onClick={() => onFitChange(true)}
            >
              Fit
            </button>
            <button
              type="button"
              className={!fit ? "seg-btn is-active" : "seg-btn"}
              onClick={() => onFitChange(false)}
            >
              100%
            </button>
          </div>
        </div>

        <div className="toolbar-right">
          <button
            type="button"
            className={showNotes ? "tool-btn is-active" : "tool-btn"}
            onClick={() => onShowNotesChange(!showNotes)}
            aria-pressed={showNotes}
            title="Toggle spec notes inside preview"
          >
            Notes
          </button>

          {frameDetail && (
            <button
              type="button"
              className="tool-btn"
              onClick={() => void copyText(frameDetail.relativePath, "path")}
              title={frameDetail.relativePath}
            >
              {copiedPath ? "Copied" : "Copy path"}
            </button>
          )}

          <button
            type="button"
            className={inspectorOpen ? "tool-btn is-active" : "tool-btn"}
            onClick={onToggleInspector}
            aria-pressed={inspectorOpen}
            title="Toggle metadata inspector (i)"
          >
            Edit
          </button>

          <div className="more-menu-wrap" ref={menuRef}>
            <button
              type="button"
              className={menuOpen ? "icon-btn is-active" : "icon-btn"}
              onClick={() => setMenuOpen((o) => !o)}
              aria-haspopup="menu"
              aria-expanded={menuOpen}
              aria-label="More actions"
              title="More actions"
            >
              ⋯
            </button>

            {menuOpen && (
              <div className="more-menu" role="menu">
                <button
                  type="button"
                  role="menuitem"
                  className="more-menu-item"
                  onClick={() => {
                    setViewMode((v) => (v === "preview" ? "source" : "preview"));
                    setMenuOpen(false);
                  }}
                >
                  <span>{viewMode === "source" ? "Visual Preview" : "HTML Source"}</span>
                </button>

                <button
                  type="button"
                  role="menuitem"
                  className="more-menu-item"
                  disabled={rebuilding}
                  onClick={() => {
                    setMenuOpen(false);
                    void onRebuildArtifact();
                  }}
                >
                  <span>{rebuilding ? "Rebuilding…" : "Rebuild HTML"}</span>
                </button>

                <button
                  type="button"
                  role="menuitem"
                  className="more-menu-item"
                  onClick={() => {
                    setMenuOpen(false);
                    onOpenNewFrame();
                  }}
                >
                  <span>+ New frame</span>
                </button>

                <div className="more-menu-sep" role="separator" />

                <button
                  type="button"
                  role="menuitem"
                  className="more-menu-item"
                  onClick={() => {
                    setMenuOpen(false);
                    onNavigateOverview();
                  }}
                >
                  <span>Overview</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      {buildToast && (
        <div
          className={buildToast.ok ? "toast-banner is-ok" : "toast-banner is-error"}
          role={buildToast.ok ? "status" : "alert"}
        >
          <span>{buildToast.message}</span>
          <button type="button" className="mini-copy-btn" onClick={onDismissToast}>
            Dismiss
          </button>
        </div>
      )}

      {error && (
        <div className="toast-banner is-error" role="alert">
          <span>{error}</span>
        </div>
      )}

      {!frameDetail && !loading && !error && (
        <div className="empty-tree" style={{ marginTop: 48 }}>
          Select a frame from the sidebar to preview it.
        </div>
      )}

      {frameDetail && viewMode === "preview" && (
        <div className="preview-viewport-wrap">
          <div className="preview-iframe-shell">
            <iframe
              ref={iframeRef}
              key={iframeSrc}
              src={iframeSrc}
              title={`Preview of ${frameDetail.frame.id}`}
              className="preview-iframe"
              onLoad={handleIframeLoad}
            />
          </div>
        </div>
      )}

      {frameDetail && viewMode === "source" && (
        <div className="source-view">
          <div className="source-header">
            <span className="meta-code">
              {frameDetail.relativePath} ·{" "}
              {new TextEncoder().encode(frameDetail.html).length.toLocaleString()} B
            </span>
            <div style={{ display: "flex", gap: 6 }}>
              <button
                type="button"
                className="tool-btn"
                onClick={() => setViewMode("preview")}
              >
                Preview
              </button>
              <button
                type="button"
                className="tool-btn"
                onClick={() => void copyText(frameDetail.html, "html")}
              >
                {copiedHtml ? "Copied HTML" : "Copy HTML"}
              </button>
            </div>
          </div>
          <pre className="source-pre">
            <code>{frameDetail.html}</code>
          </pre>
        </div>
      )}
    </div>
  );
}
