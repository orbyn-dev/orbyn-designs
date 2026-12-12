import { useEffect, useRef, useState } from "react";
import type { CreateFramePayload, FrameStatus } from "../types";
import { STATUS_OPTIONS } from "./StatusPill";

interface NewFrameModalProps {
  open: boolean;
  productId: string;
  artifactId: string;
  availableGroups: string[];
  onClose: () => void;
  onCreate: (payload: CreateFramePayload) => Promise<void>;
}

const FRAME_ID_RE = /^[a-z0-9][a-z0-9-]{1,80}$/;

export function NewFrameModal({
  open,
  productId,
  artifactId,
  availableGroups,
  onClose,
  onCreate,
}: NewFrameModalProps) {
  const [id, setId] = useState("");
  const [title, setTitle] = useState("");
  const [group, setGroup] = useState("General");
  const [status, setStatus] = useState<FrameStatus>("planned");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const idInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!open) return;
    setId("");
    setTitle("");
    setGroup(availableGroups[0] || "General");
    setStatus("planned");
    setDescription("");
    setError(null);
    setTimeout(() => idInputRef.current?.focus(), 0);
  }, [open, availableGroups]);

  useEffect(() => {
    if (!open) return;
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const cleanId = id.trim();
    if (!FRAME_ID_RE.test(cleanId)) {
      setError("Frame ID must be 2–81 lowercase alphanumeric or hyphen characters.");
      return;
    }
    if (!title.trim()) {
      setError("Title is required.");
      return;
    }
    setSubmitting(true);
    setError(null);
    try {
      await onCreate({
        id: cleanId,
        title: title.trim(),
        group: group.trim() || "General",
        status,
        description: description.trim(),
      });
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create frame.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div
      className="modal-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className="modal-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="new-frame-modal-title"
      >
        <div className="modal-header">
          <h2 id="new-frame-modal-title" className="modal-title">
            New frame in <span className="mono">{productId}/{artifactId}</span>
          </h2>
          <button type="button" className="modal-close" onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <form onSubmit={(e) => void handleSubmit(e)}>
          <div className="modal-body">
            <div className="field-group">
              <label className="field-label" htmlFor="new-frame-id">
                Frame ID
              </label>
              <input
                ref={idInputRef}
                id="new-frame-id"
                type="text"
                className="field-input mono"
                value={id}
                onChange={(e) => setId(e.target.value)}
                placeholder="e.g. crew-empty-state"
                required
              />
              <span className="field-hint">Lowercase letters, numbers, and hyphens only.</span>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="new-frame-title">
                Title
              </label>
              <input
                id="new-frame-title"
                type="text"
                className="field-input"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Empty crew state"
                required
              />
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="new-frame-group">
                Group
              </label>
              <input
                id="new-frame-group"
                type="text"
                list="orbyn-new-frame-groups"
                className="field-input"
                value={group}
                onChange={(e) => setGroup(e.target.value)}
              />
              <datalist id="orbyn-new-frame-groups">
                {availableGroups.map((g) => (
                  <option key={g} value={g} />
                ))}
              </datalist>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="new-frame-status">
                Status
              </label>
              <select
                id="new-frame-status"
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
              <label className="field-label" htmlFor="new-frame-desc">
                Description
              </label>
              <textarea
                id="new-frame-desc"
                className="field-textarea"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="What this frame shows and any pass/PR context..."
              />
            </div>

            {error && (
              <div className="inspector-status is-error" role="alert">
                {error}
              </div>
            )}
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting ? "Creating…" : "Create frame"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
