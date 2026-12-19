import { useEffect, useRef, useState } from 'react';
import { Bell, CheckCheck, ChevronRight, Menu, Search, User } from 'lucide-react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useDemoContext } from '@/app/DemoContext';
import { findNavigationItemByPath } from '@/app/navigation';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { cn } from '@/lib/cn';
import { formatTimestampUtc } from '@/lib/formatters';

export interface AppHeaderProps {
  onOpenMobileMenu: () => void;
}

export function AppHeader({ onOpenMobileMenu }: AppHeaderProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const { notifications, markNotificationRead, markAllNotificationsRead } =
    useDemoContext();
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const popoverRef = useRef<HTMLDivElement>(null);

  const activeRoute = findNavigationItemByPath(location.pathname);
  const pageTitle = activeRoute?.label ?? 'Fleet Overview';
  const groupLabel = activeRoute?.groupLabel ?? 'Operations';
  const unreadCount = notifications.filter((item) => !item.read).length;

  useEffect(() => {
    if (!notificationsOpen) return;

    function handleClickOutside(event: MouseEvent) {
      if (
        popoverRef.current &&
        !popoverRef.current.contains(event.target as Node)
      ) {
        setNotificationsOpen(false);
      }
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        setNotificationsOpen(false);
      }
    }

    window.addEventListener('mousedown', handleClickOutside);
    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('mousedown', handleClickOutside);
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [notificationsOpen]);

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
          <StatusBadge variant="info" label="DEMO DATA" showDot />
          <span className="hidden text-[12px] text-text-muted xl:inline">
            Intune: Not connected
          </span>
        </div>

        <button
          type="button"
          onClick={() => navigate('/devices')}
          aria-label="Search device inventory"
          title="Jump to Device Inventory search"
          className="flex h-8 w-8 items-center justify-center rounded-md text-text-muted transition-colors duration-150 hover:bg-text-primary/6 hover:text-text-primary"
        >
          <Search className="h-4 w-4" aria-hidden="true" />
        </button>

        <div className="relative" ref={popoverRef}>
          <button
            type="button"
            onClick={() => setNotificationsOpen((prev) => !prev)}
            aria-label={`Notifications (${unreadCount} unread)`}
            aria-expanded={notificationsOpen}
            className="relative flex h-8 w-8 items-center justify-center rounded-md text-text-muted transition-colors duration-150 hover:bg-text-primary/6 hover:text-text-primary"
          >
            <Bell className="h-4 w-4" aria-hidden="true" />
            {unreadCount > 0 ? (
              <span
                className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-error-rust"
                aria-hidden="true"
              />
            ) : null}
          </button>

          {notificationsOpen ? (
            <div
              role="dialog"
              aria-label="Demo operational notifications"
              className="absolute right-0 top-10 z-50 w-[340px] max-w-[calc(100vw-2rem)] rounded-lg border border-border bg-raised-surface"
            >
              <div className="flex items-center justify-between border-b border-border px-4 py-3">
                <div>
                  <p className="text-[13px] font-semibold text-text-primary">
                    Notifications (Demo)
                  </p>
                  <p className="text-[11px] text-text-muted">
                    {unreadCount} unread simulated events
                  </p>
                </div>
                {unreadCount > 0 ? (
                  <button
                    type="button"
                    onClick={markAllNotificationsRead}
                    className="inline-flex items-center gap-1 rounded px-2 py-1 text-[11px] font-medium text-accent-forest hover:bg-text-primary/6"
                  >
                    <CheckCheck className="h-3.5 w-3.5" aria-hidden="true" />
                    Mark all read
                  </button>
                ) : null}
              </div>

              <div className="max-h-80 divide-y divide-border overflow-y-auto">
                {notifications.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => {
                      markNotificationRead(item.id);
                      setNotificationsOpen(false);
                      navigate(item.targetRoute);
                    }}
                    className={cn(
                      'flex w-full flex-col gap-1 px-4 py-3 text-left transition-colors hover:bg-text-primary/6',
                      !item.read && 'bg-accent-forest/6',
                    )}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-[13px] font-medium text-text-primary">
                        {item.title}
                      </span>
                      {!item.read ? (
                        <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-accent-forest" />
                      ) : null}
                    </div>
                    <p className="text-[12px] leading-[1.4] text-text-muted">
                      {item.description}
                    </p>
                    <span className="font-mono text-[11px] text-text-muted">
                      {formatTimestampUtc(item.timestamp)}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          ) : null}
        </div>

        <div
          aria-label="Operator profile (Demo mode)"
          title="Demo workspace operator"
          className="flex items-center gap-2 rounded-md border border-border bg-surface px-2.5 py-1"
        >
          <div className="flex h-6 w-6 items-center justify-center rounded-full bg-raised-surface text-accent-forest">
            <User className="h-3.5 w-3.5" aria-hidden="true" />
          </div>
          <div className="hidden flex-col leading-none md:flex">
            <span className="text-[12px] font-medium text-text-primary">
              SecOps Admin
            </span>
            <span className="text-[11px] text-text-muted">Demo workspace</span>
          </div>
        </div>
      </div>
    </header>
  );
}
