import type { FrameStatus, StatusBreakdown } from "../types";

export const STATUS_OPTIONS: Array<{ value: FrameStatus; label: string }> = [
  { value: "beta", label: "Beta" },
  { value: "planned", label: "Planned" },
  { value: "post-beta", label: "Post-beta" },
  { value: "not-for-beta", label: "Not for beta" },
  { value: "preview", label: "Preview" },
  { value: "unspecified", label: "Unspecified" },
];

export const STATUS_LABEL_MAP: Record<FrameStatus, string> = {
  beta: "Beta",
  planned: "Planned",
  "post-beta": "Post-beta",
  "not-for-beta": "Not for beta",
  preview: "Preview",
  unspecified: "Unspecified",
};

export function StatusDot({ status }: { status: FrameStatus }) {
  const label = STATUS_LABEL_MAP[status] ?? status;
  return <span className="status-dot" data-status={status} title={label} aria-label={label} />;
}

export function StatusPill({
  status,
  compact = false,
}: {
  status: FrameStatus;
  compact?: boolean;
}) {
  return (
    <span
      className={compact ? "status-pill is-compact" : "status-pill"}
      data-status={status}
    >
      {STATUS_LABEL_MAP[status] ?? status}
    </span>
  );
}

export function StatusBar({
  breakdown,
  total,
  height = 4,
}: {
  breakdown: StatusBreakdown;
  total: number;
  height?: number;
}) {
  if (total <= 0) {
    return <div className="status-bar" style={{ height }} aria-hidden="true" />;
  }

  return (
    <div className="status-bar" style={{ height }} aria-hidden="true">
      {STATUS_OPTIONS.map(({ value, label }) => {
        const count = breakdown[value] ?? 0;
        if (count <= 0) return null;
        const pct = (count / total) * 100;
        return (
          <div
            key={value}
            className="status-bar-seg"
            data-status={value}
            style={{ width: `${pct}%` }}
            title={`${label}: ${count}`}
          />
        );
      })}
    </div>
  );
}
