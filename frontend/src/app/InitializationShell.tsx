import { ShieldCheck } from 'lucide-react';
import { env } from '@/lib/env';

export interface InitializationShellProps {}

export function InitializationShell(_props: InitializationShellProps) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-canvas p-6 text-text-primary">
      <section className="w-full max-w-lg rounded-lg border border-border bg-surface p-6">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-md border border-border bg-raised-surface text-accent-forest">
            <ShieldCheck className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-[0.5px] text-text-muted">
              PatchOps Platform
            </p>
            <h1 className="text-[20px] font-semibold tracking-[-0.2px] text-text-primary">
              Frontend Environment Ready
            </h1>
          </div>
        </div>

        <p className="mt-4 text-sm text-text-muted">
          React, TypeScript strict mode, Tailwind CSS, React Router, TanStack Query,
          Lucide React, and Recharts are initialized.
        </p>

        <div className="mt-4 rounded-md border border-border bg-raised-surface px-3 py-2">
          <p className="text-xs font-medium uppercase text-text-muted">
            Configured API Base URL
          </p>
          <p className="mt-1 font-mono text-[13px] text-text-primary">
            {env.apiBaseUrl}
          </p>
        </div>
      </section>
    </main>
  );
}
