import { useToast } from '../hooks/useToast';

interface ToastProps {
  toasts: ReturnType<typeof useToast>['toasts'];
}

export const Toasts = ({ toasts }: ToastProps) => {
  const getToastClasses = (type: string) => {
    switch (type) {
      case 'success':
        return 'bg-success-500 text-white';
      case 'error':
        return 'bg-danger-500 text-white';
      case 'info':
        return 'bg-primary-500 text-white';
      default:
        return 'bg-neutral-500 text-white';
    }
  };

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`px-4 py-3 rounded-xl shadow-lg ${getToastClasses(toast.type)}`}
        >
          {toast.message}
        </div>
      ))}
    </div>
  );
};
