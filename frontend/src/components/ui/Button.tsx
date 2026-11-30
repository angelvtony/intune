import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { cn } from '@/lib/cn';

export type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger';
export type ButtonSize = 'md' | 'sm';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  icon?: ReactNode;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary:
    'bg-accent-forest text-on-accent hover:bg-accent-forest-hover active:bg-accent-forest-pressed',
  secondary:
    'border border-border bg-surface text-text-primary hover:bg-raised-surface',
  ghost:
    'bg-transparent text-text-muted hover:bg-text-primary/6 hover:text-text-primary',
  danger:
    'bg-error-rust text-text-primary hover:bg-[#B8674F]',
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  md: 'h-9 px-4 text-[13px]',
  sm: 'h-8 px-3 text-[12px]',
};

export function Button({
  variant = 'primary',
  size = 'md',
  icon,
  children,
  className,
  type = 'button',
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-md font-semibold leading-none transition-colors duration-150 disabled:cursor-not-allowed disabled:opacity-40',
        VARIANT_CLASSES[variant],
        SIZE_CLASSES[size],
        className,
      )}
      {...props}
    >
      {icon ? <span className="shrink-0">{icon}</span> : null}
      {children}
    </button>
  );
}
