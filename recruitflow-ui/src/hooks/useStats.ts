import { useQuery } from '@tanstack/react-query';
import { getStats } from '../api/endpoints';
import type { Stats } from '../types';

export const useStats = () => {
  return useQuery<Stats, Error>({
    queryKey: ['stats'],
    queryFn: getStats,
    refetchInterval: 30000,
  });
};
