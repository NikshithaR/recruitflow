import { NavLink } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { healthCheck } from '../api/endpoints';

export const Sidebar = () => {
  const { data: healthData } = useQuery({
    queryKey: ['health'],
    queryFn: healthCheck,
    refetchInterval: 30000,
  });

  const isHealthy = healthData?.status === 'ok';

  const navItems = [
    { 
      path: '/', 
      label: 'Dashboard', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2zm0 0V9a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v10m-6 0a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2m0 0V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2z" />
        </svg>
      )
    },
    { 
      path: '/upload', 
      label: 'Upload Resumes', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 0 1-.88-7.903A5 5 0 1 1 21.6 6.6 3 3 0 0 1 22 9v1a3 3 0 0 1-3 3h-5.5a2.5 2.5 0 0 1-2.45-3H7z" />
        </svg>
      )
    },
    { 
      path: '/candidates', 
      label: 'Candidates', 
      icon: (
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0 1 12 0v1zm0 0h6v-1a6 6 0 0 0-9-5.197M13 7a4 4 0 11-8 0 4 4 0 0 1 8 0z" />
        </svg>
      )
    },
  ];

  return (
    <div className="w-64 bg-white border-r border-neutral-200 h-screen flex flex-col">
      <div className="p-6 border-b border-neutral-200">
        <h1 className="text-xl font-bold text-primary-600">
          RecruitFlow
        </h1>
      </div>
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center px-4 py-2 rounded-xl transition-colors ${
                isActive
                  ? 'bg-primary-50 text-primary-600 font-medium'
                  : 'text-neutral-600 hover:bg-neutral-50 hover:text-neutral-900'
              }`
            }
          >
            <span className="mr-3">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 border-t border-neutral-200">
        <div className="flex items-center">
          <div
            className={`w-3 h-3 rounded-full mr-2 ${isHealthy ? 'bg-success-500' : 'bg-danger-500'}`}
          ></div>
          <span className="text-sm text-neutral-600">
            {isHealthy ? 'Backend Online' : 'Backend Offline'}
          </span>
        </div>
      </div>
    </div>
  );
};
