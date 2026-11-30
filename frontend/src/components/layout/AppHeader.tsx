import { Bell, ChevronRight, Menu, User } from 'lucide-react';
import { useLocation } from 'react-router-dom';
import { findNavigationItemByPath } from '@/app/navigation';
import { StatusBadge } from '@/components/ui/StatusBadge';

export interface AppHeaderProps {
  onOpenMobileMenu: () => void;
}

export function AppHeader({ onOpenMobileMenu }: AppHeaderProps) {
  const location = useLocation();
  const activeRoute = findNavigationItemByPath(location.pathname);

  const pageTitle = activeRoute?.label ?? 'Fleet Overview';
  const groupLabel = activeRoute?.groupLabel ?? 'Operations';

  return (
    <header className="sticky top-0 z-30 flex h-14 shrink-0 items-center justify-between gap-4 border-b border-border bg-canvas px-4 sm:px-6">
      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md text-text-muted transition-colors duration-150 hover:bg-text-primary/6 hover:text-text-primary lg:hidden"
        >
          <Menu className="h-[18px] w-[18px]" aria-hidden="true" />
        </button>

        <nav
          aria-label="Breadcrumb"
          className="flex min-w-0 items-center gap-1.5 text-[13px]"
        >
          <span className="hidden text-text-muted sm:inline">PatchOps</span>
          <ChevronRight
            className="hidden h-3.5 w-3.5 shrink-0 text-text-muted sm:inline"
            aria-hidden="true"
          />
          <span className="hidden text-text-muted md:inline">{groupLabel}</span>
          <ChevronRight
            className="hidden h-3.5 w-3.5 shrink-0 text-text-muted md:inline"
            aria-hidden="true"
          />
          <span className="truncate font-medium text-text-primary">
            {pageTitle}
          </span>
        </nav>
      </div>

      <div className="flex shrink-0 items-center gap-3">
        <div className="hidden items-center gap-2 sm:flex">
          <span className="text-[12px] font-medium text-text-muted">
            Environment
          </span>
          <StatusBadge
            variant="warning"
            label="Not configured"
            showDot
          />
        </div>

        <button
          type="button"
          disabled
          aria-label="Notifications (placeholder, inactive)"
          title="Notifications placeholder — integration not connected"
          className="flex h-8 w-8 cursor-not-allowed items-center justify-center rounded-md text-text-muted opacity-60"
        >
          <Bell className="h-4 w-4" aria-hidden="true" />
        </button>

        <div
          aria-label="User profile placeholder"
          title="Placeholder profile — authentication is not yet configured"
          className="flex items-center gap-2 rounded-md border border-border bg-surface px-2.5 py-1"
        >
          <div className="flex h-6 w-6 items-center justify-center rounded-full bg-raised-surface text-text-muted">
            <User className="h-3.5 w-3.5" aria-hidden="true" />
          </div>
          <div className="hidden flex-col leading-none md:flex">
            <span className="text-[12px] font-medium text-text-primary">
              Admin Placeholder
            </span>
            <span className="text-[11px] text-text-muted">
              Auth not configured
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
