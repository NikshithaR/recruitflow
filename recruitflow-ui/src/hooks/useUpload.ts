import { useMutation, useQueryClient } from '@tanstack/react-query';
import { uploadResumes } from '../api/endpoints';
import type { UploadResult } from '../types';

export const useUploadResumes = () => {
  const queryClient = useQueryClient();
  return useMutation<UploadResult, Error, File[]>({
    mutationFn: (files) => uploadResumes(files),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['candidates'] });
      queryClient.invalidateQueries({ queryKey: ['stats'] });
    },
  });
};
