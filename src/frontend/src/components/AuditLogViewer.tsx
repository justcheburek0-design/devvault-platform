import React, { useState } from 'react';
import {
  ScrollText,
  Search,
  Filter,
  Download,
  ChevronDown,
  Clock,
  User,
  Activity,
  AlertTriangle,
  CheckCircle2,
  XCircle,
} from 'lucide-react';
import type { AuditLog } from '../types';

interface AuditLogViewerProps {
  logs: AuditLog[];
  loading: boolean;
}

export const AuditLogViewer: React.FC<AuditLogViewerProps> = ({ logs, loading }) => {
  const [search, setSearch] = useState('');
  const [actionFilter, setActionFilter] = useState('');
  const [resourceFilter, setResourceFilter] = useState('');
  const [showFilters, setShowFilters] = useState(false);

  const filtered = logs.filter((log) => {
    if (actionFilter && !log.action.includes(actionFilter)) return false;
    if (resourceFilter && log.resource_type !== resourceFilter) return false;
    if (
      search &&
      !log.action.toLowerCase().includes(search.toLowerCase()) &&
      !log.resource_type.toLowerCase().includes(search.toLowerCase()) &&
      !(log.details && JSON.stringify(log.details).toLowerCase().includes(search.toLowerCase()))
    )
      return false;
    return true;
  });

  const getActionIcon = (action: string) => {
    if (action.includes('delete')) return <XCircle size={14} className="text-red-400" />;
    if (action.includes('create') || action.includes('register'))
      return <CheckCircle2 size={14} className="text-green-400" />;
    if (action.includes('reveal'))
      return <AlertTriangle size={14} className="text-yellow-400" />;
    return <Activity size={14} className="text-blue-400" />;
  };

  const getActionColor = (action: string) => {
    if (action.includes('delete')) return 'text-red-400';
    if (action.includes('create') || action.includes('register')) return 'text-green-400';
    if (action.includes('reveal')) return 'text-yellow-400';
    return 'text-blue-400';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Audit Log</h2>
          <p className="text-sm text-gray-500 mt-1">
            Track all actions across your organization
          </p>
        </div>
        <button className="btn-secondary flex items-center gap-2">
          <Download size={14} />
          Export
        </button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search logs..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
          />
        </div>
        <button
          onClick={() => setShowFilters(!showFilters)}
          className={`btn-secondary flex items-center gap-2 ${showFilters ? 'bg-gray-700' : ''}`}
        >
          <Filter size={14} />
          Filters
          <ChevronDown size={14} className={`transition-transform ${showFilters ? 'rotate-180' : ''}`} />
        </button>
      </div>

      {showFilters && (
        <div className="card flex items-center gap-4">
          <div className="flex-1">
            <label className="block text-xs text-gray-500 mb-1">Action</label>
            <select
              value={actionFilter}
              onChange={(e) => setActionFilter(e.target.value)}
              className="input-field text-sm"
            >
              <option value="">All actions</option>
              <option value="auth">Authentication</option>
              <option value="secret">Secrets</option>
              <option value="project">Projects</option>
              <option value="environment">Environments</option>
              <option value="webhook">Webhooks</option>
              <option value="api_key">API Keys</option>
            </select>
          </div>
          <div className="flex-1">
            <label className="block text-xs text-gray-500 mb-1">Resource</label>
            <select
              value={resourceFilter}
              onChange={(e) => setResourceFilter(e.target.value)}
              className="input-field text-sm"
            >
              <option value="">All resources</option>
              <option value="secret">Secret</option>
              <option value="project">Project</option>
              <option value="environment">Environment</option>
              <option value="organization">Organization</option>
              <option value="webhook">Webhook</option>
              <option value="api_key">API Key</option>
            </select>
          </div>
          <button
            onClick={() => {
              setActionFilter('');
              setResourceFilter('');
              setSearch('');
            }}
            className="btn-ghost mt-4"
          >
            Clear
          </button>
        </div>
      )}

      {/* Log entries */}
      <div className="card overflow-hidden p-0">
        {loading ? (
          <div className="flex items-center justify-center py-16">
            <div className="animate-spin w-6 h-6 border-2 border-primary-500 border-t-transparent rounded-full" />
          </div>
        ) : filtered.length > 0 ? (
          <div className="divide-y divide-vault-border">
            {filtered.map((log) => (
              <div key={log.id} className="flex items-start gap-4 px-4 py-3 hover:bg-gray-800/20">
                <div className="mt-0.5">{getActionIcon(log.action)}</div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className={`text-sm font-medium ${getActionColor(log.action)}`}>
                      {log.action}
                    </span>
                    <span className="text-xs text-gray-600">on</span>
                    <span className="text-xs text-gray-400">{log.resource_type}</span>
                    {log.resource_id && (
                      <code className="text-xs text-gray-600 font-mono">
                        {log.resource_id.substring(0, 8)}
                      </code>
                    )}
                  </div>
                  {log.details && Object.keys(log.details).length > 0 && (
                    <p className="text-xs text-gray-600 mt-1 font-mono">
                      {JSON.stringify(log.details).substring(0, 120)}
                    </p>
                  )}
                </div>
                <div className="text-right flex-shrink-0">
                  <div className="flex items-center gap-1 text-xs text-gray-500">
                    <Clock size={10} />
                    {new Date(log.timestamp).toLocaleString()}
                  </div>
                  {log.ip_address && (
                    <p className="text-xs text-gray-600 mt-0.5">{log.ip_address}</p>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-16 text-gray-500">
            <ScrollText size={40} className="mb-3 opacity-30" />
            <p className="text-sm">No audit logs found</p>
          </div>
        )}
      </div>
    </div>
  );
};
