import { useQuery } from '@tanstack/react-query';
import { getCandidateById } from '../api/endpoints';
import type { Candidate } from '../types';

export const useCandidate = (id: number) => {
  return useQuery<Candidate, Error>({
    queryKey: ['candidate', id],
    queryFn: () => getCandidateById(id),
    enabled: !!id,
  });
};
