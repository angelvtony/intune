import { useEffect, useState } from 'react';
import { AlertTriangle, X } from 'lucide-react';
import { Button } from '@/components/ui/Button';

export interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: string;
  confirmLabel: string;
  confirmVariant?: 'primary' | 'danger';
  showNoteInput?: boolean;
  noteLabel?: string;
  notePlaceholder?: string;
  onConfirm: (note?: string) => void;
  onCancel: () => void;
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  confirmVariant = 'primary',
  showNoteInput = false,
  noteLabel = 'Operator note (optional)',
  notePlaceholder = 'Add review justification for simulated audit trail...',
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  const [note, setNote] = useState('');

  useEffect(() => {
    if (!open) {
      setNote('');
      return;
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        onCancel();
      }
    }

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [open, onCancel]);

  if (!open) {
    return null;
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-dialog-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-canvas/75 p-4"
      onClick={onCancel}
    >
      <div
        className="w-full max-w-[480px] rounded-lg border border-border bg-surface p-6"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4 border-b border-border pb-4">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md border border-border bg-warning-amber/12 text-warning-amber">
              <AlertTriangle className="h-5 w-5" aria-hidden="true" />
            </div>
            <h2
              id="confirm-dialog-title"
              className="text-[16px] font-semibold text-text-primary"
            >
              {title}
            </h2>
          </div>

          <button
            type="button"
            onClick={onCancel}
            aria-label="Close confirmation dialog"
            className="flex h-8 w-8 items-center justify-center rounded-md text-text-muted hover:bg-text-primary/6 hover:text-text-primary"
          >
            <X className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>

        <div className="space-y-4 py-4">
          <p className="text-[14px] leading-[1.55] text-text-muted">
            {description}
          </p>

          {showNoteInput ? (
            <div className="space-y-1.5">
              <label
                htmlFor="confirm-dialog-note"
                className="block text-[13px] font-medium text-text-primary"
              >
                {noteLabel}
              </label>
              <textarea
                id="confirm-dialog-note"
                rows={3}
                value={note}
                onChange={(event) => setNote(event.target.value)}
                placeholder={notePlaceholder}
                className="w-full rounded-md border border-border bg-raised-surface px-3 py-2 text-[13px] text-text-primary placeholder:text-text-muted focus:border-accent-forest"
              />
            </div>
          ) : null}
        </div>

        <div className="flex items-center justify-end gap-3 border-t border-border pt-4">
          <Button variant="ghost" onClick={onCancel}>
            Cancel
          </Button>
          <Button
            variant={confirmVariant}
            onClick={() => onConfirm(note)}
          >
            {confirmLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}
