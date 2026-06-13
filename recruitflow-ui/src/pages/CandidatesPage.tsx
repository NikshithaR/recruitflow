import { useState, useMemo } from 'react';
import { Link } from 'react-router-dom';
import { useCandidates, useDeleteCandidate } from '../hooks';
import { useToast } from '../hooks/useToast';
import { SkeletonRow, EmptyState, ConfirmDialog, ScoreBar } from '../components';
import { 
  getSeniorityColor, 
  getScoreColor, 
  getStatusFromScore, 
  getStatusStyle 
} from '../utils/formatters';

export const CandidatesPage = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [deleteCandidateId, setDeleteCandidateId] = useState<number | null>(null);
  
  // Filters
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [seniorityFilter, setSeniorityFilter] = useState<string>('');
  const [topRoleFilter, setTopRoleFilter] = useState<string>('');

  const { addToast } = useToast();
  const { data: candidates, isLoading, refetch } = useCandidates({
    skip: 0,
    limit: 1000, // Get a larger batch for client-side filtering
  });
  const { mutate: deleteCandidate, isPending: deletePending } = useDeleteCandidate();

  // Get all unique values for filters
  const { uniqueStatuses, uniqueSeniorities, uniqueTopRoles } = useMemo(() => {
    const statuses = new Set<string>();
    const seniorities = new Set<string>();
    const topRoles = new Set<string>();

    (candidates || []).forEach(candidate => {
      const status = getStatusFromScore(candidate.suitability_score);
      statuses.add(status);
      
      if (candidate.seniority_level) seniorities.add(candidate.seniority_level);
      if (candidate.top_recommended_role) topRoles.add(candidate.top_recommended_role);
    });

    return {
      uniqueStatuses: Array.from(statuses),
      uniqueSeniorities: Array.from(seniorities),
      uniqueTopRoles: Array.from(topRoles)
    };
  }, [candidates]);

  // Filtered candidates
  const filteredCandidates = useMemo(() => {
    if (!candidates) return [];
    
    return candidates.filter(candidate => {
      // Search by name
      const matchesSearch = searchTerm === '' || 
        (candidate.full_name && candidate.full_name.toLowerCase().includes(searchTerm.toLowerCase()));

      // Status filter
      const candidateStatus = getStatusFromScore(candidate.suitability_score);
      const matchesStatus = statusFilter === '' || candidateStatus === statusFilter;

      // Seniority filter
      const matchesSeniority = seniorityFilter === '' || candidate.seniority_level === seniorityFilter;

      // Top role filter
      const matchesTopRole = topRoleFilter === '' || candidate.top_recommended_role === topRoleFilter;

      return matchesSearch && matchesStatus && matchesSeniority && matchesTopRole;
    });
  }, [candidates, searchTerm, statusFilter, seniorityFilter, topRoleFilter]);

  // Export to CSV
  const exportToCSV = () => {
    if (!filteredCandidates || filteredCandidates.length === 0) return;

    // Create CSV header
    const headers = ['Name', 'Email', 'Status', 'Top Role', 'Score'];
    const csvRows = [headers.join(',')];

    // Add data rows
    filteredCandidates.forEach(candidate => {
      const status = getStatusFromScore(candidate.suitability_score);
      const row = [
        `"${candidate.full_name || 'Unknown'}"`,
        `"${candidate.email || ''}"`,
        `"${status}"`,
        `"${candidate.top_recommended_role || ''}"`,
        candidate.suitability_score !== null ? candidate.suitability_score : ''
      ];
      csvRows.push(row.join(','));
    });

    // Join all rows and create Blob
    const csvContent = csvRows.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.setAttribute('href', url);
    link.setAttribute('download', `candidates-${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // Paginate filtered candidates
  const paginatedCandidates = useMemo(() => {
    const start = (page - 1) * pageSize;
    return filteredCandidates.slice(start, start + pageSize);
  }, [filteredCandidates, page, pageSize]);

  const totalPages = Math.ceil(filteredCandidates.length / pageSize);

  const handleDeleteClick = (id: number) => {
    setDeleteCandidateId(id);
  };

  const handleConfirmDelete = () => {
    if (deleteCandidateId !== null) {
      deleteCandidate(deleteCandidateId, {
        onSuccess: () => {
          addToast('Candidate deleted successfully', 'success');
          setDeleteCandidateId(null);
          refetch();
        },
        onError: (error) => {
          addToast(error.message || 'Failed to delete candidate', 'error');
        },
      });
    }
  };

  const clearFilters = () => {
    setSearchTerm('');
    setStatusFilter('');
    setSeniorityFilter('');
    setTopRoleFilter('');
    setPage(1);
  };

  return (
    <div className="p-6 bg-gradient-to-br from-neutral-50 to-neutral-100 min-h-screen">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold text-neutral-900">Candidates</h1>
        <div className="flex items-center gap-3">
          <Link
            to="/upload"
            className="px-6 py-2 bg-primary-600 text-white rounded-xl font-medium shadow-sm hover:bg-primary-700 transition-colors"
          >
            Upload New Resumes
          </Link>
          {filteredCandidates.length > 0 && (
            <button
              onClick={exportToCSV}
              className="px-6 py-2 bg-neutral-800 text-white rounded-xl font-medium shadow-sm hover:bg-neutral-900 transition-colors"
            >
              Export CSV
            </button>
          )}
        </div>
      </div>

      {/* Search and Filters */}
      <div className="mb-6 space-y-4">
        <div className="relative">
          <input
            type="text"
            placeholder="Search by name..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-12 pr-12 py-3 border border-neutral-300 rounded-xl bg-white focus:ring-2 focus:ring-primary-500 focus:border-primary-500 outline-none transition-all"
          />
          <div className="absolute left-4 top-1/2 transform -translate-y-1/2 text-neutral-400">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          {searchTerm && (
            <button
              onClick={() => setSearchTerm('')}
              className="absolute right-4 top-1/2 transform -translate-y-1/2 text-neutral-400 hover:text-neutral-600 transition-colors"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-3 items-center">
          <select
            value={statusFilter}
            onChange={(e) => { setStatusFilter(e.target.value); setPage(1); }}
            className="px-3 py-2 border border-neutral-300 rounded-xl text-sm font-medium focus:ring-2 focus:ring-primary-500 outline-none bg-white"
          >
            <option value="">All Statuses</option>
            {uniqueStatuses.map(status => (
              <option key={status} value={status}>{status}</option>
            ))}
          </select>

          <select
            value={seniorityFilter}
            onChange={(e) => { setSeniorityFilter(e.target.value); setPage(1); }}
            className="px-3 py-2 border border-neutral-300 rounded-xl text-sm font-medium focus:ring-2 focus:ring-primary-500 outline-none bg-white"
          >
            <option value="">All Seniorities</option>
            {uniqueSeniorities.map(seniority => (
              <option key={seniority} value={seniority}>{seniority}</option>
            ))}
          </select>

          <select
            value={topRoleFilter}
            onChange={(e) => { setTopRoleFilter(e.target.value); setPage(1); }}
            className="px-3 py-2 border border-neutral-300 rounded-xl text-sm font-medium focus:ring-2 focus:ring-primary-500 outline-none bg-white"
          >
            <option value="">All Top Roles</option>
            {uniqueTopRoles.map(role => (
              <option key={role} value={role}>{role}</option>
            ))}
          </select>

          {(searchTerm || statusFilter || seniorityFilter || topRoleFilter) && (
            <button
              onClick={clearFilters}
              className="px-4 py-2 bg-neutral-100 text-neutral-700 rounded-xl text-sm font-medium hover:bg-neutral-200 transition-colors"
            >
              Clear Filters
            </button>
          )}
        </div>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {[...Array(pageSize)].map((_, i) => (
            <SkeletonRow key={i} />
          ))}
        </div>
      ) : filteredCandidates.length > 0 ? (
        <>
          <div className="bg-white border border-neutral-200 rounded-2xl shadow-card overflow-hidden">
            <table className="w-full">
              <thead className="bg-neutral-50 border-b border-neutral-200">
                <tr>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Name
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Email
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Status
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Seniority
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Top Role / Score
                  </th>
                  <th className="px-6 py-4 text-right text-xs font-semibold text-neutral-600 uppercase tracking-wide">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-neutral-200">
                {paginatedCandidates.map((candidate) => {
                  const status = getStatusFromScore(candidate.suitability_score);

                  return (
                    <tr key={candidate.candidate_id} className="hover:bg-neutral-50 transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <Link
                          to={`/candidates/${candidate.candidate_id}`}
                          className="flex items-center"
                        >
                          <div className="w-10 h-10 bg-gradient-to-br from-primary-100 to-primary-200 rounded-xl flex items-center justify-center text-primary-600 font-bold mr-4">
                            {candidate.full_name?.charAt(0) || '?'}
                          </div>
                          <span className="font-medium text-neutral-900">
                            {candidate.full_name || 'Unknown'}
                          </span>
                        </Link>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-neutral-600">
                        {candidate.email || 'N/A'}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusStyle(status)}`}>
                          {status}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        {candidate.seniority_level ? (
                          <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getSeniorityColor(candidate.seniority_level)}`}>
                            {candidate.seniority_level}
                          </span>
                        ) : (
                          <span className="text-sm text-neutral-400">N/A</span>
                        )}
                      </td>
                      <td className="px-6 py-4">
                        {candidate.top_recommended_role && candidate.suitability_score != null ? (
                          <div className="max-w-xs">
                            <div className="flex items-center mb-1">
                              <span
                                className={`text-sm font-medium ${getScoreColor(candidate.suitability_score)}`}
                              >
                                {candidate.top_recommended_role}
                              </span>
                            </div>
                            <ScoreBar
                              score={candidate.suitability_score}
                            />
                          </div>
                        ) : (
                          <span className="text-sm text-neutral-400">N/A</span>
                        )}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <div className="flex items-center justify-end space-x-4">
                          <Link
                            to={`/candidates/${candidate.candidate_id}`}
                            className="text-primary-600 hover:text-primary-800 font-medium transition-colors"
                          >
                            View
                          </Link>
                          <button
                            onClick={() => handleDeleteClick(candidate.candidate_id)}
                            className="text-danger-600 hover:text-danger-800 font-medium transition-colors"
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="mt-6 flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page === 1}
                className="px-4 py-2 border border-neutral-300 rounded-xl text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:bg-neutral-50 transition-colors"
              >
                Previous
              </button>
              <span className="text-sm text-neutral-600 font-medium">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage(page + 1)}
                disabled={page >= totalPages}
                className="px-4 py-2 border border-neutral-300 rounded-xl text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed hover:bg-neutral-50 transition-colors"
              >
                Next
              </button>
            </div>
            <div className="flex items-center space-x-3">
              <span className="text-sm text-neutral-600 font-medium">Show</span>
              <select
                value={pageSize}
                onChange={(e) => {
                  setPageSize(Number(e.target.value));
                  setPage(1);
                }}
                className="border border-neutral-300 rounded-xl px-3 py-2 text-sm font-medium focus:ring-2 focus:ring-primary-500 outline-none"
              >
                <option value={10}>10</option>
                <option value={20}>20</option>
                <option value={50}>50</option>
              </select>
              <span className="text-sm text-neutral-600 font-medium">per page</span>
            </div>
          </div>
        </>
      ) : (
        <EmptyState
          title="No candidates found"
          description={
            (searchTerm || statusFilter || seniorityFilter || topRoleFilter)
              ? "Try adjusting your filters or search term"
              : "Start by uploading some resumes to get started"
          }
          actionLabel="Upload Resumes"
          onAction={() => {
            window.location.href = '/upload';
          }}
        />
      )}

      <ConfirmDialog
        isOpen={deleteCandidateId !== null}
        title="Delete Candidate"
        message="Are you sure you want to delete this candidate? This action cannot be undone."
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteCandidateId(null)}
        isLoading={deletePending}
      />
    </div>
  );
};
