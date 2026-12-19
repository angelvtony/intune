import { useMemo, useState } from 'react';
import { ArrowDown, ArrowUp, ArrowUpDown, Monitor, RotateCcw, Search } from 'lucide-react';
import { useDemoContext } from '@/app/DemoContext';
import { PageContainer } from '@/components/layout/PageContainer';
import { PageHeading } from '@/components/layout/PageHeading';
import { Button } from '@/components/ui/Button';
import { DemoBanner } from '@/components/ui/DemoBanner';
import { PaginationBar } from '@/components/ui/PaginationBar';
import { StatusBadge } from '@/components/ui/StatusBadge';
import type {
  ComplianceState,
  DemoDevice,
  RiskLevel,
} from '@/data/demo';
import { DeviceDetailDrawer } from '@/features/devices/DeviceDetailDrawer';
import { useDemoDevicesQuery } from '@/hooks/useDemoData';
import { cn } from '@/lib/cn';
import {
  complianceLabel,
  formatShortDeviceId,
  formatTimestampUtc,
  healthLabel,
  riskLabel,
} from '@/lib/formatters';

export interface DeviceInventoryPageProps {}

type SortKey =
  | 'deviceName'
  | 'operatingSystem'
  | 'lastCheckIn'
  | 'patchCompliance'
  | 'riskLevel'
  | 'failedUpdatesCount'
  | 'healthStatus';

const RISK_ORDER: Record<RiskLevel, number> = { high: 3, medium: 2, low: 1 };
const COMPLIANCE_ORDER: Record<ComplianceState, number> = {
  non_compliant: 3,
  pending: 2,
  compliant: 1,
};

export function DeviceInventoryPage(_props: DeviceInventoryPageProps) {
  const { settings } = useDemoContext();
  const { data: devices = [], isLoading } = useDemoDevicesQuery();

  const [searchQuery, setSearchQuery] = useState('');
  const [osFilter, setOsFilter] = useState<string>('all');
  const [riskFilter, setRiskFilter] = useState<'all' | RiskLevel>('all');
  const [complianceFilter, setComplianceFilter] = useState<'all' | ComplianceState>('all');
  const [sortKey, setSortKey] = useState<SortKey>('riskLevel');
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);
  const [selectedDevice, setSelectedDevice] = useState<DemoDevice | null>(null);

  const osOptions = useMemo(
    () => Array.from(new Set(devices.map((d) => d.operatingSystem))).sort(),
    [devices],
  );

  const filteredDevices = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return devices
      .filter((d) => {
        if (osFilter !== 'all' && d.operatingSystem !== osFilter) return false;
        if (riskFilter !== 'all' && d.riskLevel !== riskFilter) return false;
        if (complianceFilter !== 'all' && d.patchCompliance !== complianceFilter) {
          return false;
        }
        if (!q) return true;
        return (
          d.deviceName.toLowerCase().includes(q) ||
          d.deviceId.toLowerCase().includes(q) ||
          d.serialNumber.toLowerCase().includes(q) ||
          d.osBuild.toLowerCase().includes(q) ||
          d.department.toLowerCase().includes(q)
        );
      })
      .sort((a, b) => {
        let cmp = 0;
        if (sortKey === 'riskLevel') {
          cmp = RISK_ORDER[a.riskLevel] - RISK_ORDER[b.riskLevel];
          if (cmp === 0) {
            cmp = a.illustrativeRiskScore - b.illustrativeRiskScore;
          }
        } else if (sortKey === 'patchCompliance') {
          cmp =
            COMPLIANCE_ORDER[a.patchCompliance] -
            COMPLIANCE_ORDER[b.patchCompliance];
        } else if (sortKey === 'failedUpdatesCount') {
          cmp = a.failedUpdatesCount - b.failedUpdatesCount;
        } else {
          cmp = a[sortKey].localeCompare(b[sortKey]);
        }
        return sortDir === 'asc' ? cmp : -cmp;
      });
  }, [
    devices,
    searchQuery,
    osFilter,
    riskFilter,
    complianceFilter,
    sortKey,
    sortDir,
  ]);

  const pageSize = settings.tablePageSize;
  const totalPages = Math.max(1, Math.ceil(filteredDevices.length / pageSize));
  const safePage = Math.min(currentPage, totalPages);
  const pageItems = filteredDevices.slice(
    (safePage - 1) * pageSize,
    safePage * pageSize,
  );

  function handleSort(nextKey: SortKey) {
    if (sortKey === nextKey) {
      setSortDir((prev) => (prev === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortKey(nextKey);
      setSortDir(nextKey === 'deviceName' ? 'asc' : 'desc');
    }
    setCurrentPage(1);
  }

  function renderSortIcon(column: SortKey) {
    if (sortKey !== column) {
      return <ArrowUpDown className="h-3.5 w-3.5 text-text-muted" aria-hidden="true" />;
    }
    return sortDir === 'asc' ? (
      <ArrowUp className="h-3.5 w-3.5 text-text-primary" aria-hidden="true" />
    ) : (
      <ArrowDown className="h-3.5 w-3.5 text-text-primary" aria-hidden="true" />
    );
  }

  function resetFilters() {
    setSearchQuery('');
    setOsFilter('all');
    setRiskFilter('all');
    setComplianceFilter('all');
    setCurrentPage(1);
  }

  return (
    <PageContainer>
      <PageHeading
        eyebrow="Operations · Endpoint Inventory"
        title="Device Inventory"
        description="Managed Windows endpoints, OS versions, compliance states, illustrative risk tiers, and KB patch outcomes."
        badge={<StatusBadge variant="info" label={`${devices.length} Demo Endpoints`} showDot />}
      />

      <div className="space-y-5">
        <DemoBanner
          title="Simulated endpoint inventory dataset"
          description="Device check-in timestamps, Intune IDs, and patch failure counts below belong to the local PatchOps demonstration dataset."
          badgeLabel="DEMO DATA"
        />

        <div className="overflow-hidden rounded-lg border border-border bg-surface">
          <div className="flex flex-col gap-3 border-b border-border px-4 py-3 lg:flex-row lg:items-center lg:justify-between">
            <div className="relative w-full lg:w-72">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted"
                aria-hidden="true"
              />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => {
                  setSearchQuery(e.target.value);
                  setCurrentPage(1);
                }}
                placeholder="Search hostname, ID, serial, build..."
                aria-label="Search managed devices"
                className="h-9 w-full rounded-md border border-border bg-raised-surface pl-9 pr-3 text-[13px] text-text-primary placeholder:text-text-muted focus:border-accent-forest"
              />
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              <select
                value={osFilter}
                onChange={(e) => {
                  setOsFilter(e.target.value);
                  setCurrentPage(1);
                }}
                aria-label="Filter by operating system"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All OS editions</option>
                {osOptions.map((os) => (
                  <option key={os} value={os}>
                    {os}
                  </option>
                ))}
              </select>

              <select
                value={riskFilter}
                onChange={(e) => {
                  setRiskFilter(e.target.value as 'all' | RiskLevel);
                  setCurrentPage(1);
                }}
                aria-label="Filter by risk level"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All risk levels</option>
                <option value="high">High risk</option>
                <option value="medium">Medium risk</option>
                <option value="low">Low risk</option>
              </select>

              <select
                value={complianceFilter}
                onChange={(e) => {
                  setComplianceFilter(e.target.value as 'all' | ComplianceState);
                  setCurrentPage(1);
                }}
                aria-label="Filter by compliance state"
                className="h-9 rounded-md border border-border bg-raised-surface px-3 text-[13px] text-text-primary focus:border-accent-forest"
              >
                <option value="all">All compliance states</option>
                <option value="compliant">Compliant</option>
                <option value="non_compliant">Non-compliant</option>
                <option value="pending">Pending</option>
              </select>

              {(searchQuery ||
                osFilter !== 'all' ||
                riskFilter !== 'all' ||
                complianceFilter !== 'all') && (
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

          {isLoading ? (
            <div className="space-y-2 p-4">
              {Array.from({ length: 5 }, (_, idx) => (
                <div
                  key={idx}
                  className="h-10 animate-pulse rounded bg-raised-surface"
                />
              ))}
            </div>
          ) : pageItems.length === 0 ? (
            <div className="flex flex-col items-center justify-center px-6 py-12 text-center">
              <Monitor className="h-10 w-10 text-text-muted" aria-hidden="true" />
              <h3 className="mt-3 text-[15px] font-semibold text-text-primary">
                No matching endpoints found
              </h3>
              <p className="mt-1 max-w-md text-[13px] text-text-muted">
                Adjust your search query or clear active OS, risk, and compliance filters.
              </p>
              <Button variant="secondary" size="sm" onClick={resetFilters} className="mt-4">
                Clear all filters
              </Button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px]" role="table">
                <thead className="border-b border-border bg-raised-surface text-[11px] font-semibold uppercase text-text-muted">
                  <tr>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('deviceName')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Device Name {renderSortIcon('deviceName')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">Device ID</th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('operatingSystem')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Operating System {renderSortIcon('operatingSystem')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">OS Version</th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('lastCheckIn')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Last Check-In {renderSortIcon('lastCheckIn')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('patchCompliance')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Patch Compliance {renderSortIcon('patchCompliance')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('riskLevel')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Risk Level {renderSortIcon('riskLevel')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('failedUpdatesCount')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Failed Updates {renderSortIcon('failedUpdatesCount')}
                      </button>
                    </th>
                    <th className="px-4 py-2.5">
                      <button
                        type="button"
                        onClick={() => handleSort('healthStatus')}
                        className="inline-flex items-center gap-1.5 uppercase hover:text-text-primary"
                      >
                        Device Health {renderSortIcon('healthStatus')}
                      </button>
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {pageItems.map((dev) => (
                    <tr
                      key={dev.id}
                      onClick={() => setSelectedDevice(dev)}
                      className={cn(
                        'cursor-pointer transition-colors hover:bg-text-primary/3',
                        settings.compactTableDensity ? 'h-10' : 'h-12',
                      )}
                    >
                      <td className="px-4 py-2.5 font-mono font-medium text-accent-forest">
                        {dev.deviceName}
                      </td>
                      <td
                        className="px-4 py-2.5 font-mono text-[12px] text-text-muted"
                        title={dev.deviceId}
                      >
                        {formatShortDeviceId(dev.deviceId)}
                      </td>
                      <td className="px-4 py-2.5 text-text-primary">
                        {dev.operatingSystem}
                      </td>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {dev.osVersion}{' '}
                        <span className="text-[11px] text-text-muted">
                          ({dev.osBuild})
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-4 py-2.5 font-mono text-[12px] text-text-muted">
                        {formatTimestampUtc(dev.lastCheckIn)}
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge
                          variant={
                            dev.patchCompliance === 'compliant'
                              ? 'success'
                              : dev.patchCompliance === 'non_compliant'
                                ? 'error'
                                : 'info'
                          }
                          label={complianceLabel(dev.patchCompliance)}
                          showDot
                        />
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge
                          variant={
                            dev.riskLevel === 'high'
                              ? 'error'
                              : dev.riskLevel === 'medium'
                                ? 'warning'
                                : 'success'
                          }
                          label={`${riskLabel(dev.riskLevel)} (${dev.illustrativeRiskScore}%)`}
                          showDot
                        />
                      </td>
                      <td className="px-4 py-2.5 font-mono text-text-primary">
                        {dev.failedUpdatesCount}
                      </td>
                      <td className="px-4 py-2.5">
                        <StatusBadge
                          variant={
                            dev.healthStatus === 'healthy'
                              ? 'success'
                              : dev.healthStatus === 'degraded'
                                ? 'warning'
                                : 'error'
                          }
                          label={healthLabel(dev.healthStatus)}
                          showDot
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <PaginationBar
            currentPage={safePage}
            totalPages={totalPages}
            totalItems={filteredDevices.length}
            pageSize={pageSize}
            onPageChange={setCurrentPage}
            itemLabel="endpoints"
          />
        </div>
      </div>

      <DeviceDetailDrawer
        device={selectedDevice}
        onClose={() => setSelectedDevice(null)}
      />
    </PageContainer>
  );
}
