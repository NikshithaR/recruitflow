import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useCandidate, useReanalyzeCandidate, useDeleteCandidate } from '../hooks';
import { useToast } from '../hooks/useToast';
import { Badge, ConfirmDialog, SkeletonCard } from '../components';
import { CircularScore } from '../components/CircularScore';
import { getInitials, getSeniorityColor, getStatusFromScore, getStatusStyle } from '../utils/formatters';

type Tab = 'overview' | 'roles' | 'profile' | 'raw';

export const CandidateProfilePage = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState<Tab>('overview');
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const { addToast } = useToast();

  const candidateId = Number(id);
  const { data: candidate, isLoading, error } = useCandidate(candidateId);
  const { mutate: reanalyze, isPending: reanalyzePending } = useReanalyzeCandidate(candidateId);
  const { mutate: deleteCandidate, isPending: deletePending } = useDeleteCandidate();

  const handleReanalyze = () => {
    reanalyze(undefined, {
      onSuccess: () => {
        addToast('Candidate re-analyzed successfully!', 'success');
      },
      onError: (error) => {
        addToast(error.message || 'Re-analysis failed', 'error');
      },
    });
  };

  const handleDeleteConfirm = () => {
    deleteCandidate(candidateId, {
      onSuccess: () => {
        addToast('Candidate deleted successfully', 'success');
        navigate('/candidates');
      },
      onError: (error) => {
        addToast(error.message || 'Delete failed', 'error');
      },
    });
  };

  if (isLoading) {
    return (
      <div className="p-8 space-y-6">
        <SkeletonCard />
        <SkeletonCard />
      </div>
    );
  }

  if (error || !candidate) {
    return (
      <div className="p-8">
        <div className="bg-danger-50 p-6 rounded-lg">
          <h2 className="text-lg font-semibold text-danger-800 mb-2">Candidate Not Found</h2>
          <button
            onClick={() => navigate('/candidates')}
            className="mt-4 px-4 py-2 bg-danger-600 text-white rounded-lg hover:bg-danger-700"
          >
            Back to Candidates
          </button>
        </div>
      </div>
    );
  }

  const aiAnalysis = candidate.ai_analysis;

  return (
    <div className="p-6 bg-gradient-to-br from-neutral-50 to-neutral-100 min-h-screen">
      <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card mb-6">
        <div className="flex items-start justify-between mb-6">
          <div className="flex items-center space-x-4">
            <div className="w-20 h-20 bg-gradient-to-br from-primary-100 to-primary-200 rounded-2xl flex items-center justify-center text-primary-600 font-bold text-2xl">
              {candidate.full_name ? getInitials(candidate.full_name) : '?'}
            </div>
            <div>
              <h1 className="text-2xl font-bold text-neutral-900 mb-1">
                {candidate.full_name || 'Unknown Candidate'}
              </h1>
              <p className="text-neutral-600 mb-2">{candidate.email || 'No email'}</p>
              <div className="flex items-center space-x-2 text-sm text-neutral-500">
                {candidate.phone && <span>{candidate.phone}</span>}
                {candidate.linkedin && (
                  <a
                    href={candidate.linkedin}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary-600 hover:underline"
                  >
                    LinkedIn
                  </a>
                )}
                {candidate.github && (
                  <a
                    href={candidate.github}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary-600 hover:underline"
                  >
                    GitHub
                  </a>
                )}
                {candidate.portfolio && (
                  <a
                    href={candidate.portfolio}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary-600 hover:underline"
                  >
                    Portfolio
                  </a>
                )}
              </div>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            {aiAnalysis && (
              <>
                <Badge label={aiAnalysis.domain} variant="info" />
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getSeniorityColor(aiAnalysis.seniority_level)}`}>
                  {aiAnalysis.seniority_level}
                </span>
                {aiAnalysis.recommended_roles.length > 0 && (
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusStyle(getStatusFromScore(aiAnalysis.recommended_roles[0].suitability_score))}`}>
                    {getStatusFromScore(aiAnalysis.recommended_roles[0].suitability_score)}
                  </span>
                )}
              </>
            )}
            <button
              onClick={handleReanalyze}
              disabled={reanalyzePending}
              className="px-4 py-2 border border-primary-600 text-primary-600 rounded-xl hover:bg-primary-50 disabled:opacity-50 flex items-center transition-colors"
            >
              {reanalyzePending ? (
                <>
                  <div className="w-4 h-4 border-2 border-primary-600 border-t-transparent rounded-full animate-spin mr-2"></div>
                  Analyzing...
                </>
              ) : (
                'Re-analyze'
              )}
            </button>
            <button
              onClick={() => setShowDeleteDialog(true)}
              className="px-4 py-2 bg-danger-600 text-white rounded-xl hover:bg-danger-700 transition-colors"
            >
              Delete
            </button>
          </div>
        </div>

        <div className="border-b border-neutral-200">
          <nav className="flex space-x-8">
            <TabButton
              active={activeTab === 'overview'}
              onClick={() => setActiveTab('overview')}
              label="Overview"
            />
            <TabButton
              active={activeTab === 'roles'}
              onClick={() => setActiveTab('roles')}
              label="Role Recommendations"
            />
            <TabButton
              active={activeTab === 'profile'}
              onClick={() => setActiveTab('profile')}
              label="Profile"
            />
            <TabButton
              active={activeTab === 'raw'}
              onClick={() => setActiveTab('raw')}
              label="Raw Data"
            />
          </nav>
        </div>
      </div>

      <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card">
        {activeTab === 'overview' && <OverviewTab candidate={candidate} />}
        {activeTab === 'roles' && <RolesTab analysis={aiAnalysis} />}
        {activeTab === 'profile' && <ProfileTab candidate={candidate} />}
        {activeTab === 'raw' && <RawDataTab candidate={candidate} />}
      </div>

      <ConfirmDialog
        isOpen={showDeleteDialog}
        title="Delete Candidate"
        message="Are you sure you want to delete this candidate? This action cannot be undone."
        onConfirm={handleDeleteConfirm}
        onCancel={() => setShowDeleteDialog(false)}
        isLoading={deletePending}
      />
    </div>
  );
};

const TabButton = ({ active, onClick, label }: { active: boolean; onClick: () => void; label: string }) => (
  <button
    onClick={onClick}
    className={`py-4 px-1 border-b-2 font-medium text-sm ${
      active
        ? 'border-primary-500 text-primary-600'
        : 'border-transparent text-neutral-500 hover:text-neutral-700 hover:border-neutral-300'
    }`}
  >
    {label}
  </button>
);

const OverviewTab = ({ candidate }: { candidate: any }) => {
  const analysis = candidate.ai_analysis;
  return (
    <div className="space-y-6">
      {analysis && (
        <>
          <div className="bg-primary-50 border border-primary-200 rounded-2xl p-4">
            <h3 className="text-lg font-semibold text-primary-800 mb-2">Candidate Summary</h3>
            <p className="text-primary-700">{analysis.candidate_summary}</p>
          </div>

          <div>
            <h3 className="text-md font-semibold text-neutral-900 mb-3">Strongest Skills</h3>
            <div className="flex flex-wrap gap-2">
              {analysis.strongest_skills.map((skill: string, index: number) => (
                <span
                  key={index}
                  className="px-3 py-1 bg-success-100 text-success-800 rounded-full text-sm font-medium"
                >
                  {skill}
                </span>
              ))}
            </div>
          </div>

          {analysis.strengths.length > 0 && (
            <div>
              <h3 className="text-md font-semibold text-neutral-900 mb-3">Strengths</h3>
              <ul className="space-y-2">
                {analysis.strengths.map((strength: string, index: number) => (
                  <li key={index} className="flex items-start">
                    <span className="text-success-500 mr-2 font-medium">•</span>
                    <span>{strength}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {analysis.improvement_areas.length > 0 && (
            <div>
              <h3 className="text-md font-semibold text-neutral-900 mb-3">Areas for Improvement</h3>
              <ul className="space-y-2">
                {analysis.improvement_areas.map((area: string, index: number) => (
                  <li key={index} className="flex items-start">
                    <span className="text-amber-500 mr-2 font-medium">•</span>
                    <span>{area}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
      {!analysis && (
        <div className="text-center py-12 text-neutral-500">
          No AI analysis available yet. Click "Re-analyze" to generate one.
        </div>
      )}
    </div>
  );
};

const RolesTab = ({ analysis }: { analysis: any }) => {
  if (!analysis) {
    return (
      <div className="text-center py-12 text-neutral-500">
        No recommendations yet. Click "Re-analyze" to generate.
      </div>
    );
  }

  const sortedRoles = [...analysis.recommended_roles].sort(
    (a, b) => b.suitability_score - a.suitability_score
  );

  const getScoreTextColor = (score: number) => {
    if (score >= 80) return 'text-success-600';
    if (score >= 60) return 'text-warning-600';
    return 'text-danger-600';
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      {sortedRoles.map((role, index) => (
        <div
          key={index}
          className="border border-neutral-200 rounded-2xl p-6 bg-white shadow-card hover:shadow-card-hover transition-shadow"
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-neutral-900">{role.role}</h3>
            <CircularScore score={role.suitability_score} size={60} />
          </div>
          <p className={`text-xl font-bold mb-4 ${getScoreTextColor(role.suitability_score)}`}>
            {role.suitability_score}% Match
          </p>

          {role.domain_alignment && (
            <div className="mb-3">
              <p className="text-xs font-semibold text-neutral-500 uppercase tracking-wider mb-1">
                Domain Alignment
              </p>
              <p className="text-sm text-neutral-700">{role.domain_alignment}</p>
            </div>
          )}

          {role.tech_stack_alignment && (
            <div className="mb-3">
              <p className="text-xs font-semibold text-neutral-500 uppercase tracking-wider mb-1">
                Tech Stack Alignment
              </p>
              <p className="text-sm text-neutral-700">{role.tech_stack_alignment}</p>
            </div>
          )}

          {role.career_suitability && (
            <div>
              <p className="text-xs font-semibold text-neutral-500 uppercase tracking-wider mb-1">
                Career Suitability
              </p>
              <p className="text-sm text-neutral-700">{role.career_suitability}</p>
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

const ProfileTab = ({ candidate }: { candidate: any }) => {
  // Provide safe defaults for all nested arrays
  const education = candidate.education || [];
  const experience = candidate.experience || [];
  const projects = candidate.projects || [];
  const certifications = candidate.certifications || [];
  const skills = candidate.skills || { technical: [], soft: [], languages: [] };

  return (
    <div className="space-y-8">
      {education.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-4">Education</h3>
          <div className="space-y-4">
            {education.map((edu: any, index: number) => (
              <div
                key={index}
                className="border-l-4 border-primary-500 pl-4 py-2"
              >
                <p className="font-medium text-neutral-900">{edu.degree}</p>
                <p className="text-sm text-neutral-600">{edu.institution}</p>
                {edu.year && <p className="text-xs text-neutral-500">{edu.year}</p>}
              </div>
            ))}
          </div>
        </div>
      )}

      {experience.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-4">Experience</h3>
          <div className="space-y-4">
            {experience.map((exp: any, index: number) => (
              <div
                key={index}
                className="border-l-4 border-success-500 pl-4 py-2"
              >
                <p className="font-medium text-neutral-900">{exp.role}</p>
                <p className="text-sm text-neutral-600">{exp.company_name}</p>
                {exp.duration && <p className="text-xs text-neutral-500">{exp.duration}</p>}
                {exp.description && (
                  <p className="mt-2 text-sm text-neutral-700">{exp.description}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {projects.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-4">Projects</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {projects.map((proj: any, index: number) => (
              <div key={index} className="border border-neutral-200 rounded-2xl p-4">
                <p className="font-medium text-neutral-900">{proj.title}</p>
                {proj.description && (
                  <p className="text-sm text-neutral-700">{proj.description}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {certifications.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-neutral-900 mb-4">Certifications</h3>
          <div className="flex flex-wrap gap-2">
            {certifications.map((cert: string, index: number) => (
              <span
                key={index}
                className="px-3 py-1 bg-purple-100 text-purple-800 rounded-full text-sm font-medium"
              >
                {cert}
              </span>
            ))}
          </div>
        </div>
      )}

      <div>
        <h3 className="text-lg font-semibold text-neutral-900 mb-4">Skills</h3>
        <div className="space-y-4">
          {skills.technical.length > 0 && (
            <div>
              <h4 className="text-md font-medium text-neutral-700 mb-2">Technical</h4>
              <div className="flex flex-wrap gap-2">
                {skills.technical.map((skill: string, index: number) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-primary-100 text-primary-800 rounded-full text-sm font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
          {skills.soft.length > 0 && (
            <div>
              <h4 className="text-md font-medium text-neutral-700 mb-2">Soft Skills</h4>
              <div className="flex flex-wrap gap-2">
                {skills.soft.map((skill: string, index: number) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-amber-100 text-amber-800 rounded-full text-sm font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
          {skills.languages.length > 0 && (
            <div>
              <h4 className="text-md font-medium text-neutral-700 mb-2">Languages</h4>
              <div className="flex flex-wrap gap-2">
                {skills.languages.map((lang: string, index: number) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-success-100 text-success-800 rounded-full text-sm font-medium"
                  >
                    {lang}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const RawDataTab = ({ candidate }: { candidate: any }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(JSON.stringify(candidate, null, 2));
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-neutral-900">Raw Parsed Data</h3>
        <button
          onClick={handleCopy}
          className="px-4 py-2 bg-neutral-100 text-neutral-700 rounded-xl hover:bg-neutral-200 transition-colors"
        >
          {copied ? 'Copied!' : 'Copy to Clipboard'}
        </button>
      </div>
      <pre className="bg-neutral-900 text-white p-4 rounded-2xl overflow-x-auto text-sm">
        {JSON.stringify(candidate, null, 2)}
      </pre>
    </div>
  );
};
