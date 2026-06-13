type BadgeVariant = 'info' | 'success' | 'warning' | 'error' | 'neutral';

interface BadgeProps {
  label: string;
  variant?: BadgeVariant;
  className?: string;
}

export const Badge = ({ label, variant = 'neutral', className = '' }: BadgeProps) => {
  const classes: Record<BadgeVariant, string> = {
    info: 'bg-primary-100 text-primary-800',
    success: 'bg-success-100 text-success-700',
    warning: 'bg-warning-100 text-warning-800',
    error: 'bg-danger-100 text-danger-600',
    neutral: 'bg-neutral-100 text-neutral-700',
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${classes[variant]} ${className}`}>
      {label}
    </span>
  );
};
