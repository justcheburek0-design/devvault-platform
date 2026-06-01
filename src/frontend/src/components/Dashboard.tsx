import React from 'react';
import {
  Key,
  Layers,
  FolderGit2,
  Shield,
  AlertTriangle,
  Clock,
  TrendingUp,
  Users,
  Activity,
  Lock,
} from 'lucide-react';
import type { AuditLog } from '../types';

interface DashboardStats {
  total_projects: number;
  total_environments: number;
  total_secrets: number;
  expiring_secrets: number;
  secrets_needing_rotation: number;
  recent_audit_logs: AuditLog[];
}

export const Dashboard: React.FC<{ stats: DashboardStats }> = ({ stats }) => {
  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-sm text-gray-500 mt-1">
            Overview of your secrets management
          </p>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-500">
          <Lock size={12} />
          <span>AES-256-GCM encrypted at rest</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          icon={<FolderGit2 size={20} />}
          label="Projects"
          value={stats.total_projects}
          color="blue"
        />
        <StatCard
          icon={<Layers size={20} />}
          label="Environments"
          value={stats.total_environments}
          color="green"
        />
        <StatCard
          icon={<Key size={20} />}
          label="Secrets"
          value={stats.total_secrets}
          color="purple"
        />
        <StatCard
          icon={<Shield size={20} />}
          label="Protected"
          value="100%"
          color="emerald"
        />
      </div>

      {/* Alerts */}
      {(stats.expiring_secrets > 0 || stats.secrets_needing_rotation > 0) && (
        <div className="card border-yellow-900/30 bg-yellow-900/5">
          <h3 className="text-sm font-medium text-yellow-400 mb-3 flex items-center gap-2">
            <AlertTriangle size={16} />
            Alerts
          </h3>
          <div className="space-y-2">
            {stats.expiring_secrets > 0 && (
              <div className="flex items-center gap-2 text-sm text-yellow-300/80">
                <Clock size={14} />
                <span>
                  {stats.expiring_secrets} secrets expiring within 14 days
                </span>
              </div>
            )}
            {stats.secrets_needing_rotation > 0 && (
              <div className="flex items-center gap-2 text-sm text-yellow-300/80">
                <Activity size={14} />
                <span>
                  {stats.secrets_needing_rotation} secrets need rotation
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      <div className="card">
        <h3 className="text-sm font-medium text-gray-400 mb-4">
          Recent Activity
        </h3>
        <div className="space-y-3">
          {stats.recent_audit_logs.length > 0 ? (
            stats.recent_audit_logs.map((log) => (
              <div
                key={log.id}
                className="flex items-center gap-3 py-2 border-b border-vault-border last:border-0"
              >
                <div className="w-8 h-8 bg-gray-800 rounded-full flex items-center justify-center">
                  <Activity size={14} className="text-gray-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm text-gray-300">
                    <span className="text-primary-400">
                      {log.action}
                    </span>{' '}
                    on {log.resource_type}
                  </p>
                  <p className="text-xs text-gray-600">
                    {new Date(log.timestamp).toLocaleString()}
                  </p>
                </div>
              </div>
            ))
          ) : (
            <div className="text-center py-8 text-gray-600 text-sm">
              No recent activity
            </div>
          )}
        </div>
      </div>

      {/* Security Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <div className="flex items-center gap-2 mb-2">
            <Lock size={16} className="text-green-400" />
            <span className="text-sm font-medium text-gray-300">
              Encryption
            </span>
          </div>
          <p className="text-xs text-gray-500">
            AES-256-GCM at rest, TLS 1.3 in transit
          </p>
        </div>
        <div className="card">
          <div className="flex items-center gap-2 mb-2">
            <Users size={16} className="text-blue-400" />
            <span className="text-sm font-medium text-gray-300">
              Access Control
            </span>
          </div>
          <p className="text-xs text-gray-500">
            RBAC with owner, admin, and viewer roles
          </p>
        </div>
        <div className="card">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp size={16} className="text-purple-400" />
            <span className="text-sm font-medium text-gray-300">
              Audit Trail
            </span>
          </div>
          <p className="text-xs text-gray-500">
            Full audit logging with tamper detection
          </p>
        </div>
      </div>
    </div>
  );
};

const StatCard: React.FC<{
  icon: React.ReactNode;
  label: string;
  value: number | string;
  color: string;
}> = ({ icon, label, value, color }) => {
  const colorMap: Record<string, string> = {
    blue: 'text-blue-400 bg-blue-900/20',
    green: 'text-green-400 bg-green-900/20',
    purple: 'text-purple-400 bg-purple-900/20',
    emerald: 'text-emerald-400 bg-emerald-900/20',
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-3">
        <div
          className={`w-10 h-10 rounded-lg flex items-center justify-center ${
            colorMap[color] || colorMap.blue
          }`}
        >
          {icon}
        </div>
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
      <p className="text-xs text-gray-500 mt-1">{label}</p>
    </div>
  );
};
