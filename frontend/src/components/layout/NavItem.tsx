import { NavLink } from 'react-router-dom';
import type { NavigationItemConfig } from '@/app/navigation';
import { cn } from '@/lib/cn';

export interface NavItemProps {
  item: NavigationItemConfig;
  collapsed?: boolean;
  onNavigate?: () => void;
}

export function NavItem({
  item,
  collapsed = false,
  onNavigate,
}: NavItemProps) {
  const Icon = item.icon;

  return (
    <NavLink
      to={item.path}
      onClick={onNavigate}
      title={collapsed ? item.label : undefined}
      aria-label={collapsed ? item.label : undefined}
      className={({ isActive }) =>
        cn(
          'group relative flex h-9 items-center rounded-md text-[14px] font-medium leading-[1.55] transition-colors duration-150',
          collapsed ? 'justify-center px-2' : 'gap-2.5 px-3',
          isActive
            ? 'bg-accent-forest/12 text-text-primary'
            : 'text-text-muted hover:bg-text-primary/6 hover:text-text-primary',
        )
      }
    >
      {({ isActive }) => (
        <>
          {isActive ? (
            <span
              aria-hidden="true"
              className="absolute left-0 top-1.5 bottom-1.5 w-[3px] rounded-r-sm bg-accent-forest"
            />
          ) : null}
          <Icon
            className={cn(
              'h-[18px] w-[18px] shrink-0 transition-colors duration-150',
              isActive
                ? 'text-accent-forest'
                : 'text-text-muted group-hover:text-text-primary',
            )}
            aria-hidden="true"
          />
          {!collapsed ? <span className="truncate">{item.label}</span> : null}
        </>
      )}
    </NavLink>
  );
}
