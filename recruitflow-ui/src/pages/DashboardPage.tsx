import { Link } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useStats } from '../hooks/useStats';
import { useCandidates } from '../hooks/useCandidates';
import { useTop5Candidates } from '../hooks/useTop5Candidates';
import { SkeletonCard, SkeletonRow } from '../components';
import { Badge } from '../components/Badge';
import { ScoreBar } from '../components/ScoreBar';
import { 
  formatDomain, 
  getStatusFromScore, 
  getStatusStyle 
} from '../utils/formatters';

export const DashboardPage = () => {
  const { data: stats, isLoading: statsLoading, error: statsError, refetch: refetchStats } = useStats();
  const { data: candidates, isLoading: candidatesLoading } = useCandidates({ limit: 5 });
  const { data: top5Candidates, isLoading: top5Loading } = useTop5Candidates();

  if (statsLoading) {
    return (
      <div className="p-6 space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <SkeletonCard key={i} />
          ))}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <SkeletonCard />
          <SkeletonCard />
        </div>
      </div>
    );
  }

  if (statsError) {
    return (
      <div className="p-6">
        <div className="bg-danger-50 border border-danger-200 p-6 rounded-2xl text-center">
          <h2 className="text-lg font-semibold text-danger-800 mb-2">Failed to load stats</h2>
          <button
            onClick={() => refetchStats()}
            className="px-6 py-2 bg-danger-600 text-white rounded-xl hover:bg-danger-700 transition-all duration-200 shadow-sm hover:shadow-md"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  if (!stats) return null;

  const seniorityData = Object.entries(stats.seniority_breakdown).map(([name, value]) => ({
    name,
    count: value,
  }));

  const topSkillsData = stats.top_skills.slice(0, 10).map((skill, index) => ({
    name: skill,
    count: 10 - index, // Placeholder for relative count
  }));

  const recentCandidates = candidates?.slice(0, 5) || [];

  // Helper to get rank color
  const getRankColor = (index: number) => {
    if (index === 0) return 'from-yellow-400 to-amber-600';
    if (index === 1) return 'from-neutral-300 to-neutral-500';
    if (index === 2) return 'from-orange-300 to-orange-600';
    return 'from-primary-400 to-primary-600';
  };

  return (
    <div className="p-6 bg-gradient-to-br from-neutral-50 to-neutral-100 min-h-screen">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-neutral-900 mb-2">Dashboard</h1>
          <p className="text-neutral-600">Recruitment process overview</p>
        </div>
        <Link
          to="/candidates"
          className="px-6 py-2 bg-primary-600 text-white rounded-xl font-medium shadow-sm hover:bg-primary-700 transition-colors"
        >
          View All Candidates
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard
          title="Total Candidates"
          value={stats.total_candidates}
          color="from-primary-500 to-primary-700"
        />
        <StatCard
          title="With AI Analysis"
          value={stats.total_with_ai_analysis}
          color="from-success-500 to-success-700"
        />
        <StatCard
          title="Top Domain"
          value={stats.top_domains[0] || 'N/A'}
          color="from-purple-500 to-violet-600"
        />
        <StatCard
          title="Top Skill"
          value={stats.top_skills[0] || 'N/A'}
          color="from-orange-500 to-amber-600"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-6">
        <div className="lg:col-span-2 bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
          <h3 className="text-xl font-semibold text-neutral-900 mb-4">Seniority Breakdown</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={seniorityData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
                <XAxis type="number" hide />
                <YAxis
                  dataKey="name"
                  type="category"
                  width={80}
                  tick={{ fill: '#64748b', fontSize: 12, fontWeight: 500 }}
                />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#fff',
                    border: '1px solid #e2e8f0',
                    borderRadius: '12px',
                    boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
                  }}
                />
                <Bar dataKey="count" fill="#0ea5e9" radius={[0, 8, 8, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
          <h3 className="text-xl font-semibold text-neutral-900 mb-4">Top Domains</h3>
          <div className="space-y-4">
            {stats.top_domains.map((domain, index) => {
              const percentage = 100 - index * 20;
              return (
                <div key={index}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="font-medium text-neutral-700">{formatDomain(domain)}</span>
                    <span className="text-neutral-500">{percentage}%</span>
                  </div>
                  <div className="w-full bg-neutral-200 rounded-full h-2.5">
                    <div
                      className="bg-gradient-to-r from-primary-500 to-primary-700 h-2.5 rounded-full"
                      style={{ width: `${percentage}%` }}
                    ></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-6">
        <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-neutral-900">Top 5 Candidates</h3>
          </div>
          {top5Loading ? (
            <div className="space-y-2">
              {[...Array(5)].map((_, i) => (
                <SkeletonRow key={i} />
              ))}
            </div>
          ) : (
            <div className="space-y-3">
              {top5Candidates?.map((candidate, index) => {
                const status = getStatusFromScore(candidate.suitability_score);

                return (
                  <Link
                    key={candidate.candidate_id}
                    to={`/candidates/${candidate.candidate_id}`}
                    className="flex items-center justify-between p-4 border border-neutral-200 rounded-xl hover:bg-neutral-50 transition-all duration-200 hover:shadow-card"
                  >
                    <div className="flex items-center">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center mr-4 text-white font-bold bg-gradient-to-br ${getRankColor(index)}`}>
                        {index + 1}
                      </div>
                      <div>
                        <p className="font-semibold text-neutral-900">
                          {candidate.full_name || 'Unknown'}
                        </p>
                        <p className="text-sm text-neutral-500">{candidate.email || 'No email'}</p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getStatusStyle(status)}`}>
                        {status}
                      </span>
                      {candidate.top_recommended_role && (
                        <Badge
                          label={candidate.top_recommended_role}
                          variant="success"
                        />
                      )}
                      <div className="w-24">
                        <ScoreBar
                          score={candidate.suitability_score}
                        />
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>

        <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-neutral-900">Recent Candidates</h3>
            <Link
              to="/candidates"
              className="text-sm font-medium text-primary-600 hover:text-primary-700"
            >
              View All
            </Link>
          </div>
          {candidatesLoading ? (
            <div className="space-y-2">
              {[...Array(5)].map((_, i) => (
                <SkeletonRow key={i} />
              ))}
            </div>
          ) : (
            <div className="space-y-3">
              {recentCandidates.map((candidate) => {
                const status = getStatusFromScore(candidate.suitability_score);

                return (
                  <Link
                    key={candidate.candidate_id}
                    to={`/candidates/${candidate.candidate_id}`}
                    className="flex items-center justify-between p-4 border border-neutral-200 rounded-xl hover:bg-neutral-50 transition-all duration-200 hover:shadow-card"
                  >
                    <div className="flex items-center">
                      <div className="w-10 h-10 bg-gradient-to-br from-primary-100 to-primary-200 rounded-xl flex items-center justify-center text-primary-600 font-bold mr-4">
                        {candidate.full_name?.charAt(0) || '?'}
                      </div>
                      <div>
                        <p className="font-medium text-neutral-900">
                          {candidate.full_name || 'Unknown'}
                        </p>
                        <p className="text-sm text-neutral-500">{candidate.email || 'No email'}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getStatusStyle(status)}`}>
                        {status}
                      </span>
                      {candidate.suitability_score != null && (
                        <div className="w-24">
                          <ScoreBar
                            score={candidate.suitability_score}
                            showLabel={false}
                          />
                        </div>
                      )}
                    </div>
                  </Link>
                );
              })}
            </div>
          )}
        </div>
      </div>

      <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-shadow">
        <h3 className="text-xl font-semibold text-neutral-900 mb-4">Top Skills</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={topSkillsData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" horizontal={false} />
              <XAxis type="number" hide />
              <YAxis
                dataKey="name"
                type="category"
                width={100}
                tick={{ fill: '#64748b', fontSize: 12, fontWeight: 500 }}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#fff',
                  border: '1px solid #e2e8f0',
                  borderRadius: '12px',
                  boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
                }}
              />
              <Bar dataKey="count" fill="#10b981" radius={[0, 8, 8, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

const StatCard = ({
  title,
  value,
  color
}: {
  title: string;
  value: string | number;
  color: string;
}) => {
  return (
    <div className="bg-white border border-neutral-200 rounded-2xl p-6 shadow-card hover:shadow-card-hover transition-all duration-200">
      <div className="flex items-center justify-between mb-4">
        <div className={`w-12 h-12 bg-gradient-to-br ${color} rounded-2xl flex items-center justify-center shadow-sm`}>
        </div>
      </div>
      <p className="text-sm text-neutral-600 mb-1">{title}</p>
      <p className="text-3xl font-bold text-neutral-900">{value}</p>
    </div>
  );
};
