import type { ReactNode } from 'react';
import type { LucideIcon } from 'lucide-react';
import { EmptyState } from '@/components/feedback/EmptyState';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { SectionHeading } from '@/components/ui/SectionHeading';
import { StatusBadge, type StatusBadgeVariant } from '@/components/ui/StatusBadge';

export interface ModulePlaceholderProps {
  eyebrow: string;
  title: string;
  description: string;
  statusLabel?: string;
  statusVariant?: StatusBadgeVariant;
  icon: LucideIcon;
  emptyTitle: string;
  emptyDescription: string;
  emptyDetail?: string;
  emptyAction?: ReactNode;
  plannedCapabilitiesTitle?: string;
  plannedCapabilities: readonly string[];
}

export function ModulePlaceholder({
  eyebrow,
  title,
  description,
  statusLabel = 'Awaiting setup',
  statusVariant = 'neutral',
  icon,
  emptyTitle,
  emptyDescription,
  emptyDetail,
  emptyAction,
  plannedCapabilitiesTitle = 'Planned workspace capabilities',
  plannedCapabilities,
}: ModulePlaceholderProps) {
  return (
    <PageContainer>
      <PageHeading
        eyebrow={eyebrow}
        title={title}
        description={description}
        badge={<StatusBadge variant={statusVariant} label={statusLabel} showDot />}
      />

      <div className="space-y-8">
        <EmptyState
          icon={icon}
          title={emptyTitle}
          description={emptyDescription}
          detail={emptyDetail}
          action={emptyAction}
        />

        <section className="rounded-lg border border-border bg-surface p-5">
          <SectionHeading
            eyebrow="Module Scope"
            title={plannedCapabilitiesTitle}
            className="mb-4"
          />
          <ul className="divide-y divide-border border-t border-border">
            {plannedCapabilities.map((capability) => (
              <li
                key={capability}
                className="py-2.5 text-[14px] leading-[1.55] text-text-muted"
              >
                {capability}
              </li>
            ))}
          </ul>
        </section>
      </div>
    </PageContainer>
  );
}
