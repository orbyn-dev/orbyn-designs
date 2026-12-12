import { useEffect, useState } from "react";
import type { FrameDetailResponse, FramePatchPayload, FrameStatus } from "../types";
import { STATUS_OPTIONS } from "./StatusPill";

interface FrameInspectorProps {
  frameDetail: FrameDetailResponse | null;
  availableGroups: string[];
  onSave: (patch: FramePatchPayload) => Promise<void>;
  onClose?: () => void;
}

function parseCsv(value: string): string[] {
  return value
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export function FrameInspector({
  frameDetail,
  availableGroups,
  onSave,
  onClose,
}: FrameInspectorProps) {
  const frame = frameDetail?.frame ?? null;

  const [title, setTitle] = useState("");
  const [status, setStatus] = useState<FrameStatus>("unspecified");
  const [group, setGroup] = useState("");
  const [tagsText, setTagsText] = useState("");
  const [prsText, setPrsText] = useState("");
  const [description, setDescription] = useState("");
  const [syncHtml, setSyncHtml] = useState(true);

  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<{ kind: "ok" | "error"; text: string } | null>(null);
  const [copiedField, setCopiedField] = useState<"id" | "path" | null>(null);

  useEffect(() => {
    if (!frame) return;
    setTitle(frame.title);
    setStatus(frame.status);
    setGroup(frame.group);
    setTagsText((frame.tags ?? []).join(", "));
    setPrsText((frame.linkedPrs ?? []).join(", "));
    setDescription(frame.description ?? "");
    setFeedback(null);
  }, [
    frame?.id,
    frame?.title,
    frame?.status,
    frame?.group,
    frame?.description,
    frame?.tags?.join(","),
    frame?.linkedPrs?.join(","),
  ]);

  if (!frameDetail || !frame) {
    return (
      <aside className="inspector" aria-label="Frame inspector">
        <div className="inspector-header">
          <h2 className="inspector-title">Inspector</h2>
        </div>
        <div className="inspector-body">
          <div className="empty-tree">Select a frame to inspect and edit metadata.</div>
        </div>
      </aside>
    );
  }

  const isDirty =
    title !== frame.title ||
    status !== frame.status ||
    group !== frame.group ||
    description !== (frame.description ?? "") ||
    tagsText !== (frame.tags ?? []).join(", ") ||
    prsText !== (frame.linkedPrs ?? []).join(", ");

  function handleReset() {
    if (!frame) return;
    setTitle(frame.title);
    setStatus(frame.status);
    setGroup(frame.group);
    setTagsText((frame.tags ?? []).join(", "));
    setPrsText((frame.linkedPrs ?? []).join(", "));
    setDescription(frame.description ?? "");
    setFeedback(null);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!frame) return;
    setSaving(true);
    setFeedback(null);
    try {
      await onSave({
        title: title.trim() || frame.id,
        status,
        group: group.trim() || "General",
        tags: parseCsv(tagsText),
        linkedPrs: parseCsv(prsText),
        description,
        syncHtml,
      });
      setFeedback({ kind: "ok", text: "Saved frame metadata." });
    } catch (err) {
      setFeedback({
        kind: "error",
        text: err instanceof Error ? err.message : "Failed to save frame metadata.",
      });
    } finally {
      setSaving(false);
    }
  }

  async function copyValue(val: string, which: "id" | "path") {
    try {
      await navigator.clipboard.writeText(val);
      setCopiedField(which);
      setTimeout(() => setCopiedField(null), 1500);
    } catch {
      // Ignore clipboard failures
    }
  }

  return (
    <aside className="inspector" aria-label="Frame inspector">
      <div className="inspector-header">
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <h2 className="inspector-title">Inspector</h2>
          {isDirty && <span className="dirty-badge">Unsaved</span>}
        </div>
        {onClose && (
          <button
            type="button"
            className="icon-btn"
            onClick={onClose}
            aria-label="Close inspector"
            title="Close inspector (i)"
          >
            ×
          </button>
        )}
      </div>

      <form id="inspector-form" className="inspector-body" onSubmit={(e) => void handleSubmit(e)}>
        <div className="meta-kv">
          <div className="meta-row">
            <span className="meta-label">Frame ID</span>
            <div className="meta-copy-line">
              <span className="meta-code">{frame.id}</span>
              <button
                type="button"
                className="mini-copy-btn"
                onClick={() => void copyValue(frame.id, "id")}
              >
                {copiedField === "id" ? "Copied" : "Copy"}
              </button>
            </div>
          </div>

          <div className="meta-row">
            <span className="meta-label">Agent File Path</span>
            <div className="meta-copy-line">
              <span className="meta-code">{frameDetail.relativePath}</span>
              <button
                type="button"
                className="mini-copy-btn"
                onClick={() => void copyValue(frameDetail.relativePath, "path")}
              >
                {copiedField === "path" ? "Copied" : "Copy"}
              </button>
            </div>
          </div>

          <div className="meta-copy-line">
            <span className="meta-label">Size</span>
            <span className="meta-code">{frame.bytes.toLocaleString()} B</span>
          </div>

          {frame.passes.length > 0 && (
            <div className="meta-row">
              <span className="meta-label">Passes</span>
              <div className="passes-list">
                {frame.passes.map((pass) => (
                  <span key={pass} className="pass-badge">
                    {pass}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-title">
            Title
          </label>
          <input
            id="insp-title"
            type="text"
            className="field-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-status">
            Status
          </label>
          <select
            id="insp-status"
            className="field-select"
            value={status}
            onChange={(e) => setStatus(e.target.value as FrameStatus)}
          >
            {STATUS_OPTIONS.map((opt) => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-group">
            Group
          </label>
          <input
            id="insp-group"
            type="text"
            list="orbyn-inspector-groups"
            className="field-input"
            value={group}
            onChange={(e) => setGroup(e.target.value)}
          />
          <datalist id="orbyn-inspector-groups">
            {availableGroups.map((g) => (
              <option key={g} value={g} />
            ))}
          </datalist>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-tags">
            Tags (comma-separated)
          </label>
          <input
            id="insp-tags"
            type="text"
            className="field-input"
            value={tagsText}
            onChange={(e) => setTagsText(e.target.value)}
            placeholder="e.g. sidebar, responsive"
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-prs">
            Linked PRs (comma-separated)
          </label>
          <input
            id="insp-prs"
            type="text"
            className="field-input mono"
            value={prsText}
            onChange={(e) => setPrsText(e.target.value)}
            placeholder="e.g. #2174, #2176"
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="insp-desc">
            Description / Notes
          </label>
          <textarea
            id="insp-desc"
            className="field-textarea"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>

        <label className="checkbox-row">
          <input
            type="checkbox"
            checked={syncHtml}
            onChange={(e) => setSyncHtml(e.target.checked)}
          />
          <span>Sync title/status/notes into frame HTML</span>
        </label>

        {feedback && (
          <div
            className={feedback.kind === "ok" ? "inspector-status is-ok" : "inspector-status is-error"}
            role={feedback.kind === "ok" ? "status" : "alert"}
          >
            {feedback.text}
          </div>
        )}
      </form>

      <div className="inspector-footer">
        <button
          type="button"
          className="btn-secondary"
          onClick={handleReset}
          disabled={!isDirty || saving}
        >
          Reset
        </button>
        <button
          type="submit"
          form="inspector-form"
          className="btn-primary"
          disabled={!isDirty || saving}
        >
          {saving ? "Saving…" : "Save"}
        </button>
      </div>
    </aside>
  );
}
