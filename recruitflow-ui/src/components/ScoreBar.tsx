interface ScoreBarProps {
  score: number;
  showLabel?: boolean;
}

export const ScoreBar = ({ score, showLabel = true }: ScoreBarProps) => {
  const getBarColor = (score: number) => {
    if (score >= 80) return 'bg-success-500';
    if (score >= 60) return 'bg-warning-500';
    return 'bg-danger-500';
  };

  return (
    <div className="w-full">
      {showLabel && (
        <div className="text-sm text-neutral-700 mb-1">Score: {score}%</div>
      )}
      <div className="w-full bg-neutral-200 rounded-full h-2.5">
        <div
          className={`h-2.5 rounded-full transition-all duration-300 ${getBarColor(score)}`}
          style={{ width: `${Math.min(score, 100)}%` }}
        ></div>
      </div>
    </div>
  );
};
