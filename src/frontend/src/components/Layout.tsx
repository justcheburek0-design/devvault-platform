import React from 'react';
import { clsx } from 'clsx';
import {
  LayoutDashboard,
  Key,
  Layers,
  FolderGit2,
  Settings,
  ScrollText,
  Webhook,
  KeyRound,
  ChevronLeft,
  ChevronRight,
  Shield,
  Bell,
  Search,
  LogOut,
  User,
  Moon,
} from 'lucide-react';
import { useUIStore, useAuthStore } from '../store';
import type { AppView } from '../types';

interface SidebarProps {
  currentView: AppView;
  onNavigate: (view: AppView) => void;
}

const navItems: { view: AppView; label: string; icon: React.ReactNode }[] = [
  { view: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard size={20} /> },
  { view: 'secrets', label: 'Secrets', icon: <Key size={20} /> },
  { view: 'environments', label: 'Environments', icon: <Layers size={20} /> },
  { view: 'projects', label: 'Projects', icon: <FolderGit2 size={20} /> },
  { view: 'audit', label: 'Audit Log', icon: <ScrollText size={20} /> },
  { view: 'webhooks', label: 'Webhooks', icon: <Webhook size={20} /> },
  { view: 'api-keys', label: 'API Keys', icon: <KeyRound size={20} /> },
  { view: 'settings', label: 'Settings', icon: <Settings size={20} /> },
];

export const Sidebar: React.FC<SidebarProps> = ({ currentView, onNavigate }) => {
  const { sidebarOpen, toggleSidebar } = useUIStore();

  return (
    <aside
      className={clsx(
        'fixed left-0 top-0 h-full bg-vault-card border-r border-vault-border z-40 transition-all duration-300 flex flex-col',
        sidebarOpen ? 'w-64' : 'w-16'
      )}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 h-16 border-b border-vault-border">
        <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center flex-shrink-0">
          <Shield size={18} className="text-white" />
        </div>
        {sidebarOpen && (
          <span className="text-lg font-bold text-white tracking-tight">
            DevVault
          </span>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-2 space-y-1 overflow-y-auto">
        {navItems.map((item) => (
          <button
            key={item.view}
            onClick={() => onNavigate(item.view)}
            className={clsx(
              'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors duration-150',
              currentView === item.view
                ? 'bg-primary-600/20 text-primary-400 border-l-2 border-primary-500'
                : 'text-gray-400 hover:text-white hover:bg-gray-800/60'
            )}
          >
            <span className="flex-shrink-0">{item.icon}</span>
            {sidebarOpen && (
              <span className="text-sm font-medium">{item.label}</span>
            )}
          </button>
        ))}
      </nav>

      {/* Collapse toggle */}
      <div className="p-2 border-t border-vault-border">
        <button
          onClick={toggleSidebar}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 text-gray-500 hover:text-white rounded-lg hover:bg-gray-800/60 transition-colors"
        >
          {sidebarOpen ? (
            <>
              <ChevronLeft size={18} />
              <span className="text-xs">Collapse</span>
            </>
          ) : (
            <ChevronRight size={18} />
          )}
        </button>
      </div>
    </aside>
  );
};

export const Header: React.FC = () => {
  const { user, logout } = useAuthStore();
  const { sidebarOpen } = useUIStore();

  return (
    <header
      className={clsx(
        'fixed top-0 right-0 h-16 bg-vault-card/80 backdrop-blur-sm border-b border-vault-border z-30 flex items-center justify-between px-6 transition-all duration-300',
        sidebarOpen ? 'left-64' : 'left-16'
      )}
    >
      {/* Search */}
      <div className="flex items-center gap-3 flex-1 max-w-xl">
        <div className="relative flex-1">
          <Search
            size={16}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500"
          />
          <input
            type="text"
            placeholder="Search secrets, projects..."
            className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
          />
        </div>
      </div>

      {/* Right side */}
      <div className="flex items-center gap-3">
        <button className="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-gray-800/60 transition-colors relative">
          <Bell size={18} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" />
        </button>
        <button className="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-gray-800/60 transition-colors">
          <Moon size={18} />
        </button>
        <div className="w-px h-6 bg-vault-border" />
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-primary-600/30 rounded-full flex items-center justify-center">
            <User size={14} className="text-primary-400" />
          </div>
          <span className="text-sm text-gray-300">
            {user?.full_name || user?.email || 'User'}
          </span>
        </div>
        <button
          onClick={logout}
          className="p-2 text-gray-400 hover:text-red-400 rounded-lg hover:bg-gray-800/60 transition-colors"
          title="Logout"
        >
          <LogOut size={18} />
        </button>
      </div>
    </header>
  );
};

export const MainLayout: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const { sidebarOpen, currentView, setCurrentView } = useUIStore();

  return (
    <div className="min-h-screen bg-vault-dark">
      <Sidebar currentView={currentView} onNavigate={setCurrentView} />
      <Header />
      <main
        className={clsx(
          'pt-16 min-h-screen transition-all duration-300',
          sidebarOpen ? 'ml-64' : 'ml-16'
        )}
      >
        <div className="p-6">{children}</div>
      </main>
    </div>
  );
};
