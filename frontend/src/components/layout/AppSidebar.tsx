import { useEffect } from 'react';
import { PanelLeftClose, PanelLeftOpen, X } from 'lucide-react';
import { Link } from 'react-router-dom';
import { NAVIGATION_GROUPS } from '@/app/navigation';
import { NavItem } from '@/components/layout/NavItem';
import { cn } from '@/lib/cn';

export interface AppSidebarProps {
  collapsed: boolean;
  mobileOpen: boolean;
  onToggleCollapse: () => void;
  onCloseMobile: () => void;
}

export function AppSidebar({
  collapsed,
  mobileOpen,
  onToggleCollapse,
  onCloseMobile,
}: AppSidebarProps) {
  useEffect(() => {
    if (!mobileOpen) {
      return;
    }

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        onCloseMobile();
      }
    }

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [mobileOpen, onCloseMobile]);

  const showLabels = mobileOpen || !collapsed;

  return (
    <>
      {mobileOpen ? (
        <div
          className="fixed inset-0 z-40 bg-canvas/75 lg:hidden"
          aria-hidden="true"
          onClick={onCloseMobile}
        />
      ) : null}

      <aside
        aria-label="Primary Navigation"
        className={cn(
          'fixed inset-y-0 left-0 z-50 flex flex-col border-r border-border bg-sidebar transition-[width,transform] duration-150 lg:static lg:translate-x-0',
          mobileOpen ? 'w-[240px] translate-x-0' : '-translate-x-full lg:translate-x-0',
          collapsed ? 'lg:w-16' : 'lg:w-[240px]',
        )}
      >
        <div
          className={cn(
            'flex h-14 shrink-0 items-center border-b border-border',
            showLabels ? 'justify-between px-4' : 'justify-center px-2',
          )}
        >
          <Link
            to="/overview"
            onClick={onCloseMobile}
            className="flex items-center gap-2.5 rounded-md py-1 text-text-primary"
            aria-label="PatchOps Fleet Overview"
          >
            <svg
              viewBox="0 0 28 28"
              fill="none"
              className="h-7 w-7 shrink-0"
              aria-hidden="true"
            >
              <rect
                x="0.5"
                y="0.5"
                width="27"
                height="27"
                rx="5.5"
                fill="#1C2931"
                stroke="#35444A"
              />
              <path
                d="M8.5 8.5h6.5a3.5 3.5 0 0 1 0 7H8.5v-7Z"
                stroke="#83AE91"
                strokeWidth="2"
              />
              <path
                d="M8.5 15.5V20"
                stroke="#83AE91"
                strokeWidth="2"
                strokeLinecap="round"
              />
              <circle cx="19" cy="18.5" r="2" fill="#83AE91" />
            </svg>
            {showLabels ? (
              <div className="flex flex-col">
                <span className="text-[15px] font-semibold leading-tight tracking-[-0.2px] text-text-primary">
                  PatchOps
                </span>
                <span className="text-[11px] leading-tight text-text-muted">
                  Endpoint Analytics
                </span>
              </div>
            ) : null}
          </Link>

          {mobileOpen ? (
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close navigation menu"
              className="flex h-8 w-8 items-center justify-center rounded-md text-text-muted hover:bg-text-primary/6 hover:text-text-primary lg:hidden"
            >
              <X className="h-4 w-4" aria-hidden="true" />
            </button>
          ) : null}
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4" aria-label="Sidebar">
          <div className="space-y-4">
            {NAVIGATION_GROUPS.map((group, groupIndex) => (
              <div
                key={group.id}
                className={cn(
                  groupIndex > 0 && 'border-t border-border pt-4',
                )}
              >
                {showLabels ? (
                  <p className="mb-1.5 px-3 text-[11px] font-semibold uppercase leading-[1.3] tracking-[0.5px] text-text-muted">
                    {group.label}
                  </p>
                ) : null}
                <ul className="space-y-0.5">
                  {group.items.map((item) => (
                    <li key={item.id}>
                      <NavItem
                        item={item}
                        collapsed={!showLabels}
                        onNavigate={onCloseMobile}
                      />
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </nav>

        <div className="hidden shrink-0 border-t border-border p-3 lg:block">
          <button
            type="button"
            onClick={onToggleCollapse}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className={cn(
              'flex h-9 w-full items-center rounded-md text-[13px] font-medium text-text-muted transition-colors duration-150 hover:bg-text-primary/6 hover:text-text-primary',
              collapsed ? 'justify-center px-2' : 'gap-2.5 px-3',
            )}
          >
            {collapsed ? (
              <PanelLeftOpen className="h-4 w-4 shrink-0" aria-hidden="true" />
            ) : (
              <>
                <PanelLeftClose
                  className="h-4 w-4 shrink-0"
                  aria-hidden="true"
                />
                <span>Collapse sidebar</span>
              </>
            )}
          </button>
        </div>
      </aside>
    </>
  );
}
