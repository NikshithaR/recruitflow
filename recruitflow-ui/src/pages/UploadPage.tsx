import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Dropzone } from '../components/Dropzone';
import { Badge } from '../components/Badge';
import { CircularScore } from '../components/CircularScore';
import { useUploadResumes } from '../hooks/useUpload';
import { useToast } from '../hooks/useToast';
import { formatProcessingTime, getSeniorityColor, getScoreColor } from '../utils/formatters';
import type { UploadResult, AcceptedFile, RejectedFile, BatchSummary } from '../types';

export const UploadPage = () => {
  const [files, setFiles] = useState<File[]>([]);
  const [uploadResult, setUploadResult] = useState<UploadResult | null>(null);
  const { mutate, isPending } = useUploadResumes();
  const { addToast } = useToast();

  const handleFilesSelected = (selectedFiles: File[]) => {
    setFiles(selectedFiles);
    setUploadResult(null);
  };

  const handleRemoveFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleUpload = () => {
    mutate(files, {
      onSuccess: (data) => {
        setUploadResult(data);
        setFiles([]);
        addToast('Upload completed successfully!', 'success');
      },
      onError: (error) => {
        addToast(error.message || 'Upload failed', 'error');
      },
    });
  };

  const handleReset = () => {
    setFiles([]);
    setUploadResult(null);
  };

  return (
    <div className="p-6 bg-gradient-to-br from-neutral-50 to-neutral-100 min-h-screen">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-neutral-900 mb-8">Upload Resumes</h1>

        {!uploadResult ? (
          <>
            <Dropzone
              files={files}
              onFilesSelected={handleFilesSelected}
              onRemoveFile={handleRemoveFile}
            />
            {files.length > 0 && (
              <div className="mt-6">
                <button
                  onClick={handleUpload}
                  disabled={isPending}
                  className="w-full bg-primary-600 text-white py-3 px-4 rounded-xl font-medium hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center transition-colors"
                >
                  {isPending ? (
                    <span className="flex items-center">
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></div>
                      Processing...
                    </span>
                  ) : (
                    `Upload ${files.length} Resume${files.length > 1 ? 's' : ''}`
                  )}
                </button>
              </div>
            )}
          </>
        ) : (
          <UploadResults
            result={uploadResult}
            onReset={handleReset}
          />
        )}
      </div>
    </div>
  );
};

const UploadResults = ({ result, onReset }: { result: UploadResult; onReset: () => void }) => {
  return (
    <div className="space-y-6">
      <BatchSummaryCard summary={result.batch_summary} />
      {result.accepted.length > 0 && <AcceptedFilesList files={result.accepted} />}
      {result.rejected.length > 0 && <RejectedFilesList files={result.rejected} />}
      <button
        onClick={onReset}
        className="mt-4 px-4 py-2 bg-neutral-100 text-neutral-700 rounded-xl hover:bg-neutral-200 transition-colors"
      >
        Upload More Files
      </button>
    </div>
  );
};

const BatchSummaryCard = ({ summary }: { summary: BatchSummary }) => {
  return (
    <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card">
      <h2 className="text-lg font-semibold text-neutral-900 mb-4">Batch Summary</h2>
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <StatItem label="Total Files" value={summary.total_files} />
        <StatItem label="Accepted" value={summary.accepted_count} color="text-success-600" />
        <StatItem label="Rejected" value={summary.rejected_count} color="text-danger-600" />
        <StatItem label="Duplicates" value={summary.duplicates_count} />
        <StatItem label="AI Analysis Success" value={summary.ai_analysis_success} color="text-primary-600" />
        <StatItem
          label="Total Time"
          value={formatProcessingTime(summary.total_batch_time_ms)}
        />
      </div>
    </div>
  );
};

const StatItem = ({ label, value, color = 'text-neutral-900' }: { label: string; value: string | number; color?: string }) => {
  return (
    <div>
      <p className="text-sm text-neutral-500">{label}</p>
      <p className={`text-xl font-bold ${color}`}>{value}</p>
    </div>
  );
};

const AcceptedFilesList = ({ files }: { files: AcceptedFile[] }) => {
  return (
    <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card">
      <h3 className="text-md font-semibold text-neutral-900 mb-4">Accepted Files</h3>
      <div className="space-y-4">
        {files.map((file, index) => (
          <div key={index} className="border border-neutral-200 rounded-2xl p-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="font-medium text-neutral-900">{file.saved_as}</p>
                <p className="text-sm text-neutral-500">{file.status === 'duplicate' ? 'Duplicate' : 'New'}</p>
              </div>
              <Link
                to={`/candidates/${file.candidate_id}`}
                className="px-3 py-1 bg-primary-600 text-white text-sm rounded-xl hover:bg-primary-700 transition-colors"
              >
                View Profile
              </Link>
            </div>
            {file.ai_analysis && (
              <div className="mt-4 flex items-center space-x-6">
                <div>
                  <Badge label={file.ai_analysis.domain} variant="info" />
                  <Badge
                    label={file.ai_analysis.seniority_level}
                    className={getSeniorityColor(file.ai_analysis.seniority_level)}
                  />
                </div>
                {file.ai_analysis.recommended_roles.length > 0 && (
                  <div className="flex items-center space-x-2">
                    <div>
                      <p className="text-xs text-neutral-500 mb-1">Top Role</p>
                      <div className="flex items-center">
                        <CircularScore
                          score={file.ai_analysis.recommended_roles[0].suitability_score}
                          size={40}
                        />
                        <span
                          className={`ml-2 text-sm font-medium ${getScoreColor(
                            file.ai_analysis.recommended_roles[0].suitability_score
                          )}`}
                        >
                          {file.ai_analysis.recommended_roles[0].role}
                        </span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

const RejectedFilesList = ({ files }: { files: RejectedFile[] }) => {
  return (
    <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card">
      <h3 className="text-md font-semibold text-neutral-900 mb-4">Rejected Files</h3>
      <div className="space-y-2">
        {files.map((file, index) => (
          <div key={index} className="flex items-center justify-between p-3 bg-danger-50 rounded-xl">
            <span className="text-sm text-danger-800">{file.filename}</span>
            <span className="text-xs text-danger-600">{file.reason}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
