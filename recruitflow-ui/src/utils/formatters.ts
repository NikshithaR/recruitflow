export const formatScore = (score: number): string => {
  return `${score}%`;
};

export const getScoreColor = (score: number): string => {
  if (score >= 80) return 'text-success-600';
  if (score >= 60) return 'text-amber-600';
  return 'text-danger-600';
};

export const formatExperienceYears = (years: number): string => {
  return `${years} years`;
};

export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${Number((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
};

export const getInitials = (name: string): string => {
  return name
    .split(' ')
    .map(n => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
};

export const formatDomain = (domain: string): string => {
  return domain.charAt(0).toUpperCase() + domain.slice(1);
};

export const getSeniorityColor = (level: string): string => {
  switch (level.toLowerCase()) {
    case 'fresher':
      return 'bg-primary-100 text-primary-800';
    case 'junior':
      return 'bg-success-100 text-success-700';
    case 'mid-level':
      return 'bg-warning-100 text-warning-800';
    case 'senior':
      return 'bg-purple-100 text-purple-800';
    default:
      return 'bg-neutral-100 text-neutral-700';
  }
};

export const formatProcessingTime = (ms: number): string => {
  return `${(ms / 1000).toFixed(1)}s`;
};

export const getStatusFromScore = (score: number | null | undefined): 'Accepted' | 'Rejected' | 'Pending' => {
  if (score == null) return 'Pending';
  if (score >= 40) return 'Accepted';
  return 'Rejected';
};

export const getStatusStyle = (status: 'Accepted' | 'Rejected' | 'Pending'): string => {
  switch (status) {
    case 'Accepted':
      return 'bg-success-100 text-success-700';
    case 'Rejected':
      return 'bg-danger-100 text-danger-600';
    case 'Pending':
      return 'bg-neutral-100 text-neutral-700';
    default:
      return 'bg-neutral-100 text-neutral-700';
  }
};
