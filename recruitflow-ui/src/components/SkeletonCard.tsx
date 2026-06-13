export const SkeletonCard = () => {
  return (
    <div className="p-6 border border-neutral-200 rounded-xl bg-white shadow-sm">
      <div className="h-6 bg-neutral-200 rounded w-1/2 mb-4 animate-pulse"></div>
      <div className="space-y-3">
        <div className="h-4 bg-neutral-200 rounded w-full animate-pulse"></div>
        <div className="h-4 bg-neutral-200 rounded w-5/6 animate-pulse"></div>
        <div className="h-4 bg-neutral-200 rounded w-4/6 animate-pulse"></div>
      </div>
    </div>
  );
};
