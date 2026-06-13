import { useMutation, useQueryClient } from '@tanstack/react-query';
import { reanalyzeCandidate } from '../api/endpoints';
import type { Candidate } from '../types';

export const useReanalyzeCandidate = (id: number) => {
  const queryClient = useQueryClient();
  return useMutation<Candidate, Error, void>({
    mutationFn: () => reanalyzeCandidate(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidate', id] });
    },
  });
};
