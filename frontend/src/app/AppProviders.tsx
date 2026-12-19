import type { ReactNode } from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter } from 'react-router-dom';
import { DemoProvider } from '@/app/DemoContext';
import { queryClient } from '@/app/queryClient';

export interface AppProvidersProps {
  children: ReactNode;
}

export function AppProviders({ children }: AppProvidersProps) {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <DemoProvider>{children}</DemoProvider>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
