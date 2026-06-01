import React, { useState } from 'react';
import {
  Layers,
  Plus,
  Edit3,
  Trash2,
  Shield,
  X,
  Lock,
  Unlock,
  FolderPlus,
} from 'lucide-react';
import { api } from '../api/client';
import type { Environment } from '../types';

interface EnvironmentManagerProps {
  environments: Environment[];
  projectId: string;
  onRefresh: () => void;
}

export const EnvironmentManager: React.FC<EnvironmentManagerProps> = ({
  environments,
  projectId,
  onRefresh,
}) => {
  const [showCreate, setShowCreate] = useState(false);
  const [showDelete, setShowDelete] = useState<string | null>(null);
  const [name, setName] = useState('');
  const [slug, setSlug] = useState('');
  const [isProtected, setIsProtected] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.createEnvironment(projectId, { name, slug, is_protected: isProtected });
      setName('');
      setSlug('');
      setIsProtected(false);
      setShowCreate(false);
      onRefresh();
    } catch {
      setLoading(false);
    }
  };

  const handleDelete = async (envId: string) => {
    try {
      await api.deleteEnvironment(envId);
      setShowDelete(null);
      onRefresh();
    } catch {
      /* ignore */
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">Environments</h2>
          <p className="text-sm text-gray-500 mt-1">
            Manage deployment environments and their secrets
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus size={16} />
          Add Environment
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {environments.map((env) => (
          <div key={env.id} className="card hover:border-primary-500/30 transition-colors">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-blue-900/20 rounded-lg flex items-center justify-center">
                  <Layers size={16} className="text-blue-400" />
                </div>
                <div>
                  <h3 className="text-sm font-medium text-white">{env.name}</h3>
                  <code className="text-xs text-gray-500">{env.slug}</code>
                </div>
              </div>
              {env.is_protected && (
                <span className="badge badge-yellow text-[10px]">
                  <Lock size={10} className="mr-1" />
                  Protected
                </span>
              )}
            </div>
            <div className="flex items-center justify-between mt-4 pt-3 border-t border-vault-border">
              <div className="flex items-center gap-1 text-xs text-gray-500">
                <Shield size={12} />
                <span>Encrypted</span>
              </div>
              <div className="flex items-center gap-1">
                <button className="p-1.5 text-gray-500 hover:text-white rounded hover:bg-gray-800">
                  <Edit3 size={14} />
                </button>
                <button
                  onClick={() => setShowDelete(env.id)}
                  className="p-1.5 text-gray-500 hover:text-red-400 rounded hover:bg-gray-800"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {environments.length === 0 && (
        <div className="card flex flex-col items-center justify-center py-16">
          <Layers size={48} className="text-gray-700 mb-4" />
          <p className="text-gray-500 mb-4">No environments yet</p>
          <button
            onClick={() => setShowCreate(true)}
            className="btn-primary flex items-center gap-2"
          >
            <FolderPlus size={16} />
            Create First Environment
          </button>
        </div>
      )}

      {/* Create Modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-md w-full mx-4">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white">Add Environment</h3>
              <button onClick={() => setShowCreate(false)} className="p-1 text-gray-500 hover:text-white">
                <X size={18} />
              </button>
            </div>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Name</label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Production"
                  className="input-field"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1">Slug</label>
                <input
                  type="text"
                  value={slug}
                  onChange={(e) => setSlug(e.target.value)}
                  placeholder="e.g. production"
                  className="input-field font-mono"
                  required
                />
              </div>
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={isProtected}
                  onChange={(e) => setIsProtected(e.target.checked)}
                  className="rounded bg-vault-dark border-vault-border"
                />
                <span className="text-sm text-gray-400">Protected (requires confirmation to modify)</span>
              </label>
              <div className="flex justify-end gap-3 pt-2">
                <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary">
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={loading}>
                  {loading ? 'Creating...' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Delete Modal */}
      {showDelete && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-sm w-full mx-4 text-center">
            <p className="text-white mb-4">Delete this environment and all its secrets?</p>
            <div className="flex justify-center gap-3">
              <button onClick={() => setShowDelete(null)} className="btn-secondary">Cancel</button>
              <button onClick={() => handleDelete(showDelete)} className="btn-danger">Delete</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
