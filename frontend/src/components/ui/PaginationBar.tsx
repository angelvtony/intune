import { ChevronLeft, ChevronRight } from 'lucide-react';
import { cn } from '@/lib/cn';

export interface PaginationBarProps {
  currentPage: number;
  totalPages: number;
  totalItems: number;
  pageSize: number;
  onPageChange: (page: number) => void;
  itemLabel?: string;
}

export function PaginationBar({
  currentPage,
  totalPages,
  totalItems,
  pageSize,
  onPageChange,
  itemLabel = 'items',
}: PaginationBarProps) {
  const start = totalItems === 0 ? 0 : (currentPage - 1) * pageSize + 1;
  const end = Math.min(currentPage * pageSize, totalItems);
  const safeTotalPages = Math.max(1, totalPages);

  return (
    <div className="flex flex-col items-center justify-between gap-2 border-t border-border bg-raised-surface px-4 py-2.5 text-[13px] text-text-muted sm:flex-row">
      <span>
        Showing <span className="font-mono text-text-primary">{start}</span>–
        <span className="font-mono text-text-primary">{end}</span> of{' '}
        <span className="font-mono text-text-primary">{totalItems}</span>{' '}
        {itemLabel}
      </span>

      <div className="flex items-center gap-1">
        <button
          type="button"
          disabled={currentPage <= 1}
          onClick={() => onPageChange(currentPage - 1)}
          aria-label="Previous page"
          className="inline-flex h-7 items-center gap-1 rounded px-2 text-[12px] font-medium text-text-muted hover:bg-text-primary/6 hover:text-text-primary disabled:cursor-not-allowed disabled:opacity-40"
        >
          <ChevronLeft className="h-3.5 w-3.5" aria-hidden="true" />
          Prev
        </button>

        {Array.from({ length: safeTotalPages }, (_, idx) => idx + 1).map(
          (pageNum) => (
            <button
              key={pageNum}
              type="button"
              onClick={() => onPageChange(pageNum)}
              aria-current={pageNum === currentPage ? 'page' : undefined}
              className={cn(
                'h-7 min-w-7 rounded px-2 font-mono text-[12px] font-medium transition-colors',
                pageNum === currentPage
                  ? 'bg-accent-forest/15 text-accent-forest'
                  : 'text-text-muted hover:bg-text-primary/6 hover:text-text-primary',
              )}
            >
              {pageNum}
            </button>
          ),
        )}

        <button
          type="button"
          disabled={currentPage >= safeTotalPages}
          onClick={() => onPageChange(currentPage + 1)}
          aria-label="Next page"
          className="inline-flex h-7 items-center gap-1 rounded px-2 text-[12px] font-medium text-text-muted hover:bg-text-primary/6 hover:text-text-primary disabled:cursor-not-allowed disabled:opacity-40"
        >
          Next
          <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}
