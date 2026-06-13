import { useQuery } from '@tanstack/react-query';
import { getTop5Candidates } from '../api/endpoints';

export const useTop5Candidates = () => {
  return useQuery({
    queryKey: ['top5Candidates'],
    queryFn: getTop5Candidates,
  });
};
