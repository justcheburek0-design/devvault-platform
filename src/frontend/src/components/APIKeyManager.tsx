import React, { useState } from 'react';
import {
  KeyRound,
  Plus,
  Trash2,
  Eye,
  EyeOff,
  Copy,
  CheckCircle2,
  Search,
} from 'lucide-react';
import { api } from '../api/client';
import type { APIKey } from '../types';

interface APIKeyManagerProps {
  apiKeys: APIKey[];
  onRefresh: () => void;
}

export const APIKeyManager: React.FC<APIKeyManagerProps> = ({ apiKeys, onRefresh }) => {
  const [showCreate, setShowCreate] = useState(false);
  const [showRevoke, setShowRevoke] = useState<string | null>(null);
  const [name, setName] = useState('');
  const [scopes, setScopes] = useState('read');
  const [loading, setLoading] = useState(false);
  const [createdKey, setCreatedKey] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [search, setSearch] = useState('');

  const filtered = apiKeys.filter(
    (k) =>
      search === '' ||
      k.name.toLowerCase().includes(search.toLowerCase()) ||
      k.scopes.some((s) => s.includes(search.toLowerCase()))
  );

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const result = await api.createAPIKey({
        name,
        scopes: scopes.split(',').map((s) => s.trim()),
      });
      setCreatedKey(result.api_key || result.prefix);
      setLoading(false);
      onRefresh();
    } catch {
      setLoading(false);
    }
  };

  const handleRevoke = async (id: string) => {
    try {
      await api.revokeAPIKey(id);
      setShowRevoke(null);
      onRefresh();
    } catch {
      /* ignore */
    }
  };

  const copyKey = async () => {
    if (createdKey) {
      await navigator.clipboard.writeText(createdKey);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white">API Keys</h2>
          <p className="text-sm text-gray-500 mt-1">
            Manage programmatic access to your vault
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus size={16} />
          Create Key
        </button>
      </div>

      {/* Warning */}
      <div className="card border-yellow-900/30 bg-yellow-900/5">
        <p className="text-sm text-yellow-300/80 flex items-start gap-2">
          <KeyRound size={16} className="flex-shrink-0 mt-0.5" />
          <span>
            API keys provide full access to your vault. Store them securely and
            never commit them to version control.
          </span>
        </p>
      </div>

      {/* Search */}
      <div className="relative max-w-md">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
        <input
          type="text"
          placeholder="Search API keys..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
        />
      </div>

      {/* Keys list */}
      <div className="space-y-3">
        {filtered.map((key) => (
          <div key={key.id} className="card flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-10 h-10 bg-purple-900/20 rounded-lg flex items-center justify-center">
                <KeyRound size={18} className="text-purple-400" />
              </div>
              <div>
                <h3 className="text-sm font-medium text-white">{key.name}</h3>
                <div className="flex items-center gap-2 mt-1">
                  <code className="text-xs text-gray-500 font-mono">
                    {key.prefix}••••
                  </code>
                  <span className="text-xs text-gray-600">•</span>
                  <div className="flex gap-1">
                    {key.scopes.map((s) => (
                      <span key={s} className="badge badge-blue text-[10px]">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
                <p className="text-xs text-gray-600 mt-1">
                  Last used:{' '}
                  {key.last_used_at
                    ? new Date(key.last_used_at).toLocaleString()
                    : 'Never'}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <span
                className={`badge text-xs ${
                  key.is_active ? 'badge-green' : 'badge-red'
                }`}
              >
                {key.is_active ? 'Active' : 'Revoked'}
              </span>
              {key.is_active && (
                <button
                  onClick={() => setShowRevoke(key.id)}
                  className="btn-ghost text-red-400 hover:text-red-300"
                >
                  Revoke
                </button>
              )}
            </div>
          </div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="card flex flex-col items-center justify-center py-16 text-gray-500">
          <KeyRound size={40} className="mb-3 opacity-30" />
          <p className="text-sm">No API keys found</p>
        </div>
      )}

      {/* Created key modal */}
      {createdKey && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-white mb-2">
              API Key Created
            </h3>
            <p className="text-sm text-gray-400 mb-4">
              Copy your key now. You won't be able to see it again.
            </p>
            <div className="flex items-center gap-2 bg-vault-dark rounded-lg p-3 mb-4">
              <code className="text-sm font-mono text-yellow-400 flex-1 break-all">
                {createdKey}
              </code>
              <button onClick={copyKey} className="p-1.5 text-gray-500 hover:text-white">
                {copied ? (
                  <CheckCircle2 size={16} className="text-green-400" />
                ) : (
                  <Copy size={16} />
                )}
              </button>
            </div>
            <button
              onClick={() => {
                setCreatedKey(null);
                setShowCreate(false);
              }}
              className="btn-primary w-full"
            >
              Done
            </button>
          </div>
        </div>
      )}

      {/* Create modal */}
      {showCreate && !createdKey && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-white mb-6">Create API Key</h3>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">Name</label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. CI/CD Pipeline"
                  className="input-field"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1">Scopes</label>
                <input
                  type="text"
                  value={scopes}
                  onChange={(e) => setScopes(e.target.value)}
                  placeholder="read, write (comma-separated)"
                  className="input-field"
                />
              </div>
              <div className="flex justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => setShowCreate(false)}
                  className="btn-secondary"
                >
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

      {/* Revoke modal */}
      {showRevoke && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-sm w-full mx-4 text-center">
            <p className="text-white mb-4">Revoke this API key?</p>
            <p className="text-xs text-gray-500 mb-4">
              Any applications using this key will lose access.
            </p>
            <div className="flex justify-center gap-3">
              <button onClick={() => setShowRevoke(null)} className="btn-secondary">
                Cancel
              </button>
              <button
                onClick={() => handleRevoke(showRevoke)}
                className="btn-danger"
              >
                Revoke
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
