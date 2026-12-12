import type { ProductsPayload, ThemeMode } from "../types";
import { SidebarToggleIcon } from "./PreviewStage";
import { STATUS_OPTIONS, StatusBar } from "./StatusPill";

interface OverviewDashboardProps {
  productsPayload: ProductsPayload;
  theme: ThemeMode;
  onThemeChange: (theme: ThemeMode) => void;
  sidebarOpen: boolean;
  onToggleSidebar: () => void;
  onSelectProduct: (productId: string) => void;
  onSelectArtifact: (productId: string, artifactId: string) => void;
}

export function OverviewDashboard({
  productsPayload,
  theme,
  onThemeChange,
  sidebarOpen,
  onToggleSidebar,
  onSelectProduct,
  onSelectArtifact,
}: OverviewDashboardProps) {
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
          <span className="toolbar-frame-title">All products</span>
          <span className="toolbar-subtitle">
            {productsPayload.totalProducts} products · {productsPayload.totalArtifacts}{" "}
            artifacts · {productsPayload.totalFrames.toLocaleString()} frames
          </span>
        </div>
        <div className="toolbar-right">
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
        </div>
      </header>

      <div className="overview-page">
        <section className="overview-hero" aria-label="Catalog summary">
          <div className="overview-hero-top">
            <div>
              <h2 className="overview-title">Orbyn Design Catalog</h2>
              <p className="overview-subtitle">
                Browse, inspect, and manage extracted frame sources across all Orbyn product lines.
              </p>
            </div>
            <div className="overview-metrics">
              <div className="metric-block">
                <span className="metric-value">{productsPayload.totalFrames.toLocaleString()}</span>
                <span className="metric-label">Frames</span>
              </div>
              <div className="metric-block">
                <span className="metric-value">{productsPayload.totalArtifacts}</span>
                <span className="metric-label">Artifacts</span>
              </div>
              <div className="metric-block">
                <span className="metric-value">{productsPayload.totalProducts}</span>
                <span className="metric-label">Products</span>
              </div>
            </div>
          </div>

          <StatusBar
            breakdown={productsPayload.statusBreakdown}
            total={productsPayload.totalFrames}
            height={8}
          />

          <div className="status-legend">
            {STATUS_OPTIONS.map(({ value, label }) => {
              const count = productsPayload.statusBreakdown[value] ?? 0;
              return (
                <span key={value} className="legend-item">
                  <span
                    className="status-bar-seg"
                    data-status={value}
                    style={{ width: 9, height: 9, borderRadius: 999, display: "inline-block" }}
                  />
                  <span>
                    {label}: <strong className="mono">{count.toLocaleString()}</strong>
                  </span>
                </span>
              );
            })}
          </div>
        </section>

        <section className="product-grid" aria-label="Product lines">
          {productsPayload.products.map((product) => (
            <article key={product.id} className="product-card">
              <div className="product-card-head">
                <div>
                  <h3 className="product-card-title">{product.name}</h3>
                  <p className="product-card-desc">{product.description}</p>
                </div>
                <button
                  type="button"
                  className="product-card-open"
                  onClick={() => onSelectProduct(product.id)}
                >
                  Open
                </button>
              </div>

              <div className="product-item-row">
                <span className="tree-summary">
                  {product.artifacts.length} artifact{product.artifacts.length === 1 ? "" : "s"}
                </span>
                <span className="count-badge">{product.totalFrames.toLocaleString()} frames</span>
              </div>

              <StatusBar
                breakdown={product.statusBreakdown}
                total={product.totalFrames}
                height={5}
              />

              <div className="product-card-artifacts">
                {product.artifacts.map((art) => (
                  <button
                    key={art.id}
                    type="button"
                    className="artifact-chip-btn"
                    onClick={() => onSelectArtifact(product.id, art.id)}
                  >
                    <span className="mono">{art.id}</span>
                    <span className="count-badge">{art.totalFrames}</span>
                  </button>
                ))}
              </div>
            </article>
          ))}
        </section>
      </div>
    </div>
  );
}
