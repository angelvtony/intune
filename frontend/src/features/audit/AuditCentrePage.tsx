import { useMemo, useState } from 'react';
import { ClipboardList, RotateCcw, Search } from 'lucide-react';
import { useDemoContext } from '@/app/DemoContext';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { Button } from '@/components/ui/Button';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type { AuditEventCategory, AuditOutcome } from '@/data/demo';
import { formatTimestampUtc } from '@/lib/formatters';

export interface AuditCentrePageProps {}

type DateWindowFilter = 'all' | '24h' | '7d' | '30d';

const REFERENCE_NOW_MS = new Date('2026-12-04T15:00:00Z').getTime();

export function AuditCentrePage(_props: AuditCentrePageProps) {
  const { auditLogs } = useDemoContext();

  const [searchQuery, setSearchQuery] = useState('');
  const [categoryFilter, setCategoryFilter] = useState<'all' | AuditEventCategory>('all');
  const [outcomeFilter, setOutcomeFilter] = useState<'all' | AuditOutcome>('all');
  const [dateWindow, setDateWindow] = useState<DateWindowFilter>('all');

  const filteredLogs = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return auditLogs.filter((entry) => {
      if (categoryFilter !== 'all' && entry.category !== categoryFilter) {
        return false;
      }
      if (outcomeFilter !== 'all' && entry.outcome !== outcomeFilter) {
        return false;
      }
      if (dateWindow !== 'all') {
        const entryMs = new Date(entry.timestamp).getTime();
        const maxAgeHours =
          dateWindow === '24h' ? 24 : dateWindow === '7d' ? 24 * 7 : 24 * 30;
        const diffHours = Math.max(0, (REFERENCE_NOW_MS - entryMs) / (1000 * 60 * 60));
        if (diffHours > maxAgeHours) {
          return false;
        }
      }
      if (!q) return true;
      return (
        entry.actor.toLowerCase().includes(q) ||
        entry.action.toLowerCase().includes(q) ||
        entry.targetResource.toLowerCase().includes(q) ||
        entry.details.toLowerCase().includes(q)
      );
    });
  }, [auditLogs, searchQuery, categoryFilter, outcomeFilter, dateWindow]);

  function resetFilters() {
    setSearchQuery('');
    setCategoryFilter('all');
    setOutcomeFilter('all');
    setDateWindow('all');
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Governance · Simulated Audit Trail"
        title="Audit Centre"
        description="Chronological record of simulated remediation approvals, rejections, policy updates, and connector checks."
        badge={<StatusBadge variant="info" label="Simulated Events" showDot />}
      />

      <div className="space-y-5">
        <DemoBanner
          variant="warning"
          badgeLabel="SIMULATED AUDIT LOG"
          title="Simulated demonstration audit events — distinct from production security audit records"
          description="Entries below reflect local demonstration history plus simulated events appended when you approve, reject, complete remediations, or save preferences in this browser session."
        />

        <section className="overflow-hidden rounded-lg border border-border bg-surface">
          <div className="flex flex-col gap-3 border-b border-border px-4 py-3 lg:flex-row lg:items-center lg:justify-between">
            <div className="relative w-full lg:w-72">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted"
                aria-hidden="true"
              />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search actor, action, target..."
                aria-label="Search audit events"
                className="h-9 w-full rounded-md border border-border bg-raised-surface pl-9 pr-3 text-[13px] text-text-primary placeholder:text-text-muted focus:border-accent-forest"
              />
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              <select
                value={categoryFilter}
                onChange={(e) =>
                  setCategoryFilter(e.target.value as 'all' | AuditEventCategory)
                }
                aria-label="Filter by event category"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All categories</option>
                <option value="Remediation">Remediation</option>
                <option value="Policy & Settings">Policy & Settings</option>
                <option value="Synchronization">Synchronization</option>
                <option value="Model Governance">Model Governance</option>
              </select>

              <select
                value={dateWindow}
                onChange={(e) => setDateWindow(e.target.value as DateWindowFilter)}
                aria-label="Filter by date range"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All dates</option>
                <option value="24h">Last 24 hours</option>
                <option value="7d">Last 7 days</option>
                <option value="30d">Last 30 days</option>
              </select>

              <select
                value={outcomeFilter}
                onChange={(e) =>
                  setOutcomeFilter(e.target.value as 'all' | AuditOutcome)
                }
                aria-label="Filter by outcome"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All outcomes</option>
                <option value="Simulated">Simulated</option>
                <option value="Success">Success</option>
                <option value="Rejected">Rejected</option>
                <option value="Failed">Failed</option>
              </select>

              {(searchQuery ||
                categoryFilter !== 'all' ||
                outcomeFilter !== 'all' ||
                dateWindow !== 'all') && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={resetFilters}
                  icon={<RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />}
                >
                  Reset
                </Button>
              )}
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-[13px]">
              <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                <tr>
                  <th className="px-4 py-2.5">Timestamp</th>
                  <th className="px-4 py-2.5">User / Actor</th>
                  <th className="px-4 py-2.5">Event Category</th>
                  <th className="px-4 py-2.5">Action</th>
                  <th className="px-4 py-2.5">Target Resource</th>
                  <th className="px-4 py-2.5">Outcome</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filteredLogs.length === 0 ? (
                  <tr>
                    <td
                      colSpan={6}
                      className="px-4 py-10 text-center text-text-muted"
                    >
                      <div className="flex flex-col items-center gap-2">
                        <ClipboardList className="h-6 w-6 text-text-muted" aria-hidden="true" />
                        <span>No simulated audit entries match your filters.</span>
                      </div>
                    </td>
                  </tr>
                ) : (
                  filteredLogs.map((entry) => (
                    <tr
                      key={entry.id}
                      className="transition-colors hover:bg-text-primary/3"
                    >
                      <td className="whitespace-nowrap px-4 py-3 align-top font-mono text-[12px] text-text-muted">
                        {formatTimestampUtc(entry.timestamp)}
                      </td>
                      <td className="px-4 py-3 align-top text-text-primary">
                        {entry.actor}
                      </td>
                      <td className="px-4 py-3 align-top">
                        <StatusBadge variant="neutral" label={entry.category} />
                      </td>
                      <td className="max-w-sm px-4 py-3 align-top">
                        <p className="font-medium text-text-primary">
                          {entry.action}
                        </p>
                        <p className="mt-0.5 text-[12px] text-text-muted">
                          {entry.details}
                        </p>
                      </td>
                      <td className="px-4 py-3 align-top font-mono text-[12px] text-accent-forest">
                        {entry.targetResource}
                      </td>
                      <td className="px-4 py-3 align-top">
                        <StatusBadge
                          variant={
                            entry.outcome === 'Success'
                              ? 'success'
                              : entry.outcome === 'Simulated'
                                ? 'info'
                                : 'error'
                          }
                          label={entry.outcome}
                          showDot
                        />
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </PageContainer>
  );
}
