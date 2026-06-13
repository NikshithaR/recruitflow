import { useMutation, useQueryClient } from '@tanstack/react-query';
import { deleteCandidate } from '../api/endpoints';

export const useDeleteCandidate = () => {
  const queryClient = useQueryClient();
  return useMutation<{ deleted: boolean }, Error, number>({
    mutationFn: (id) => deleteCandidate(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates'] });
      queryClient.invalidateQueries({ queryKey: ['stats'] });
    },
  });
};
