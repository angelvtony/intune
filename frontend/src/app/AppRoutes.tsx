import { Navigate, Route, Routes } from 'react-router-dom';
import { InitializationShell } from '@/app/InitializationShell';

export interface AppRoutesProps {}

export function AppRoutes(_props: AppRoutesProps) {
  return (
    <Routes>
      <Route path="/" element={<InitializationShell />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
