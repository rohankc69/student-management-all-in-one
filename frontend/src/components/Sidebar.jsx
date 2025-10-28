import { Link, useLocation } from 'react-router-dom';
import { Home, TestTube, TrendingUp, Plug, Bell, Settings, BookOpen, FileText, Globe } from 'lucide-react';

const Sidebar = () => {
  const location = useLocation();

  const menuItems = [
    { path: '/', label: 'Dashboard', icon: Home },
    { path: '/accuracy-test', label: 'Accuracy Test', icon: TestTube },
    { path: '/predictions', label: 'Predictions', icon: TrendingUp },
    { path: '/api-integration', label: 'API Integration', icon: Plug },
    { path: '/automation', label: 'Automation', icon: Bell },
    { path: '/setup', label: 'System Setup', icon: Settings },
    { path: '/universal-services', label: 'Universal Services', icon: Globe },
    { path: '/how-to-use', label: 'How to Use', icon: BookOpen },
    { path: '/technical-docs', label: 'Technical Docs', icon: FileText },
  ];

  return (
    <div className="w-64 bg-gradient-to-b from-primary-800 to-primary-900 text-white min-h-screen">
      <div className="p-6">
        <h1 className="text-2xl font-bold mb-2">AI Prediction</h1>
        <p className="text-primary-200 text-sm">Student Grade System</p>
      </div>
      
      <nav className="mt-6">
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center px-6 py-3 transition-colors ${
                isActive
                  ? 'bg-primary-700 border-l-4 border-white'
                  : 'hover:bg-primary-700/50'
              }`}
            >
              <Icon className="w-5 h-5 mr-3" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
};

export default Sidebar;
