export const SkeletonRow = () => {
  return (
    <div className="flex items-center space-x-4 p-4">
      <div className="w-12 h-12 bg-neutral-200 rounded-full animate-pulse"></div>
      <div className="flex-1 space-y-2">
        <div className="h-4 bg-neutral-200 rounded w-1/3 animate-pulse"></div>
        <div className="h-3 bg-neutral-200 rounded w-2/3 animate-pulse"></div>
      </div>
      <div className="w-24 h-8 bg-neutral-200 rounded animate-pulse"></div>
    </div>
  );
};
