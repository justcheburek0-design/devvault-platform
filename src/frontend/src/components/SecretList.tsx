import React, { useState } from 'react';
import { clsx } from 'clsx';
import {
  Key,
  Plus,
  Search,
  Eye,
  EyeOff,
  Copy,
  Trash2,
  Edit3,
  Clock,
  Tag,
  AlertTriangle,
  CheckCircle2,
  X,
  ChevronDown,
  Filter,
  Download,
  Upload,
  RotateCcw,
  FolderOpen,
} from 'lucide-react';
import { api } from '../api/client';
import { useUIStore } from '../store';
import type { Secret, Environment } from '../types';

interface SecretListProps {
  secrets: Secret[];
  environments: Environment[];
  onRefresh: () => void;
}

export const SecretList: React.FC<SecretListProps> = ({
  secrets,
  environments,
  onRefresh,
}) => {
  const [search, setSearch] = useState('');
  const [selectedEnv, setSelectedEnv] = useState<string>(
    environments[0]?.id || ''
  );
  const [revealedKeys, setRevealedKeys] = useState<Set<string>>(new Set());
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState<string | null>(null);
  const [showImportModal, setShowImportModal] = useState(false);

  const filteredSecrets = secrets.filter(
    (s) =>
      s.environment_id === selectedEnv &&
      (search === '' ||
        s.key.toLowerCase().includes(search.toLowerCase()) ||
        s.description?.toLowerCase().includes(search.toLowerCase()) ||
        s.tags.some((t) => t.toLowerCase().includes(search.toLowerCase())))
  );

  const toggleReveal = async (secretId: string) => {
    if (revealedKeys.has(secretId)) {
      setRevealedKeys((prev) => {
        const next = new Set(prev);
        next.delete(secretId);
        return next;
      });
    } else {
      try {
        const value = await api.getSecretValue(secretId);
        setRevealedKeys((prev) => new Set(prev).add(secretId));
      } catch {
        /* ignore */
      }
    }
  };

  const copyToClipboard = async (text: string, key: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedKey(key);
      setTimeout(() => setCopiedKey(null), 2000);
    } catch {
      /* ignore */
    }
  };

  const handleDelete = async (secretId: string) => {
    try {
      await api.deleteSecret(secretId);
      setShowDeleteModal(null);
      onRefresh();
    } catch {
      /* ignore */
    }
  };

  return (
    <div className="space-y-4">
      {/* Toolbar */}
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3 flex-1">
          <div className="relative flex-1 max-w-md">
            <Search
              size={16}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500"
            />
            <input
              type="text"
              placeholder="Search secrets..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
            />
          </div>
          <select
            value={selectedEnv}
            onChange={(e) => setSelectedEnv(e.target.value)}
            className="px-3 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 focus:outline-none focus:border-primary-500"
          >
            {environments.map((env) => (
              <option key={env.id} value={env.id}>
                {env.name}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowImportModal(true)}
            className="btn-secondary flex items-center gap-2 text-sm"
          >
            <Upload size={14} />
            Import
          </button>
          <button
            onClick={() => setShowCreateModal(true)}
            className="btn-primary flex items-center gap-2 text-sm"
          >
            <Plus size={14} />
            Add Secret
          </button>
        </div>
      </div>

      {/* Stats bar */}
      <div className="flex items-center gap-4 text-xs text-gray-500">
        <span>{filteredSecrets.length} secrets</span>
        <span>•</span>
        <span>
          {filteredSecrets.filter((s) => s.expires_at).length} with expiry
        </span>
        <span>•</span>
        <span>
          {
            filteredSecrets.filter(
              (s) => s.rotation_days && s.last_rotated_at
            ).length
          }{' '}
          with rotation
        </span>
      </div>

      {/* Secrets table */}
      <div className="card overflow-hidden p-0">
        <table className="w-full">
          <thead>
            <tr className="border-b border-vault-border text-left">
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Key
              </th>
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Value
              </th>
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Tags
              </th>
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Version
              </th>
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th className="px-4 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-vault-border">
            {filteredSecrets.map((secret) => (
              <tr
                key={secret.id}
                className="hover:bg-gray-800/30 transition-colors"
              >
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <Key size={14} className="text-primary-400" />
                    <span className="font-mono text-sm text-gray-200">
                      {secret.key}
                    </span>
                  </div>
                  {secret.description && (
                    <p className="text-xs text-gray-500 mt-0.5 ml-6">
                      {secret.description}
                    </p>
                  )}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <code className="text-xs font-mono text-gray-400 bg-gray-800/50 px-2 py-1 rounded">
                      {revealedKeys.has(secret.id)
                        ? secret.value
                        : '••••••••'}
                    </code>
                    <button
                      onClick={() => toggleReveal(secret.id)}
                      className="p-1 text-gray-500 hover:text-white rounded"
                    >
                      {revealedKeys.has(secret.id) ? (
                        <EyeOff size={14} />
                      ) : (
                        <Eye size={14} />
                      )}
                    </button>
                    <button
                      onClick={() =>
                        copyToClipboard(
                          revealedKeys.has(secret.id) ? secret.value : '••••••••',
                          secret.id
                        )
                      }
                      className="p-1 text-gray-500 hover:text-white rounded"
                    >
                      {copiedKey === secret.id ? (
                        <CheckCircle2 size={14} className="text-green-400" />
                      ) : (
                        <Copy size={14} />
                      )}
                    </button>
                  </div>
                </td>
                <td className="px-4 py-3">
                  <div className="flex flex-wrap gap-1">
                    {secret.tags.map((tag) => (
                      <span
                        key={tag}
                        className="badge badge-blue text-[10px]"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                </td>
                <td className="px-4 py-3">
                  <span className="text-xs text-gray-400">
                    v{secret.version_number}
                  </span>
                </td>
                <td className="px-4 py-3">
                  {secret.expires_at && (
                    <span className="badge badge-yellow text-[10px]">
                      <Clock size={10} className="mr-1" />
                      Expires
                    </span>
                  )}
                  {secret.rotation_days && (
                    <span className="badge badge-blue text-[10px] ml-1">
                      <RotateCcw size={10} className="mr-1" />
                      Rotation
                    </span>
                  )}
                  {!secret.expires_at && !secret.rotation_days && (
                    <span className="badge badge-green text-[10px]">
                      Active
                    </span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-1">
                    <button className="p-1.5 text-gray-500 hover:text-white rounded hover:bg-gray-800">
                      <Edit3 size={14} />
                    </button>
                    <button
                      onClick={() => setShowDeleteModal(secret.id)}
                      className="p-1.5 text-gray-500 hover:text-red-400 rounded hover:bg-gray-800"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {filteredSecrets.length === 0 && (
          <div className="flex flex-col items-center justify-center py-16 text-gray-500">
            <Key size={40} className="mb-3 opacity-30" />
            <p className="text-sm">No secrets found</p>
            <p className="text-xs mt-1">
              {search
                ? 'Try a different search term'
                : 'Add your first secret to get started'}
            </p>
          </div>
        )}
      </div>

      {/* Create Modal */}
      {showCreateModal && (
        <CreateSecretModal
          environmentId={selectedEnv}
          onClose={() => setShowCreateModal(false)}
          onCreated={() => {
            setShowCreateModal(false);
            onRefresh();
          }}
        />
      )}

      {/* Delete Modal */}
      {showDeleteModal && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-md w-full mx-4">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 bg-red-900/30 rounded-full flex items-center justify-center">
                <AlertTriangle size={20} className="text-red-400" />
              </div>
              <div>
                <h3 className="text-white font-medium">Delete Secret</h3>
                <p className="text-xs text-gray-500">
                  This action cannot be undone
                </p>
              </div>
            </div>
            <p className="text-sm text-gray-400 mb-6">
              Are you sure you want to delete this secret? All version history
              will be preserved in the audit log.
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setShowDeleteModal(null)}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDelete(showDeleteModal)}
                className="btn-danger"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Import Modal */}
      {showImportModal && (
        <ImportSecretsModal
          environmentId={selectedEnv}
          onClose={() => setShowImportModal(false)}
          onImported={() => {
            setShowImportModal(false);
            onRefresh();
          }}
        />
      )}
    </div>
  );
};

// Create Secret Modal
const CreateSecretModal: React.FC<{
  environmentId: string;
  onClose: () => void;
  onCreated: () => void;
}> = ({ environmentId, onClose, onCreated }) => {
  const [key, setKey] = useState('');
  const [value, setValue] = useState('');
  const [description, setDescription] = useState('');
  const [tags, setTags] = useState('');
  const [rotationDays, setRotationDays] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.createSecret({
        environment_id: environmentId,
        key,
        value,
        description: description || undefined,
        tags: tags
          .split(',')
          .map((t) => t.trim())
          .filter(Boolean),
        rotation_days: rotationDays ? parseInt(rotationDays) : undefined,
      });
      onCreated();
    } catch {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="card max-w-lg w-full mx-4">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-white">Add Secret</h3>
          <button
            onClick={onClose}
            className="p-1 text-gray-500 hover:text-white rounded"
          >
            <X size={18} />
          </button>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Key</label>
            <input
              type="text"
              value={key}
              onChange={(e) => setKey(e.target.value)}
              placeholder="e.g. DATABASE_URL"
              className="input-field font-mono"
              required
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">Value</label>
            <textarea
              value={value}
              onChange={(e) => setValue(e.target.value)}
              placeholder="Secret value..."
              className="input-field font-mono"
              rows={3}
              required
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">
              Description
            </label>
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional description"
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">
              Tags (comma-separated)
            </label>
            <input
              type="text"
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              placeholder="e.g. database, production"
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">
              Rotation (days)
            </label>
            <input
              type="number"
              value={rotationDays}
              onChange={(e) => setRotationDays(e.target.value)}
              placeholder="e.g. 90"
              className="input-field"
              min="1"
            />
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={onClose} className="btn-secondary">
              Cancel
            </button>
            <button
              type="submit"
              className="btn-primary"
              disabled={loading}
            >
              {loading ? 'Creating...' : 'Create Secret'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

// Import Secrets Modal
const ImportSecretsModal: React.FC<{
  environmentId: string;
  onClose: () => void;
  onImported: () => void;
}> = ({ environmentId, onClose, onImported }) => {
  const [text, setText] = useState('');
  const [format, setFormat] = useState('env');
  const [loading, setLoading] = useState(false);

  const handleImport = async () => {
    setLoading(true);
    try {
      let secrets: any[] = [];
      if (format === 'env' || format === 'dotenv') {
        text.split('\n').forEach((line) => {
          const trimmed = line.trim();
          if (trimmed && !trimmed.startsWith('#') && trimmed.includes('=')) {
            const eqIdx = trimmed.indexOf('=');
            secrets.push({
              key: trimmed.substring(0, eqIdx).trim(),
              value: trimmed
                .substring(eqIdx + 1)
                .trim()
                .replace(/^["']|["']$/g, ''),
            });
          }
        });
      } else if (format === 'json') {
        const parsed = JSON.parse(text);
        secrets = Object.entries(parsed).map(([key, value]) => ({
          key,
          value: String(value),
        }));
      }
      await api.bulkImportSecrets(environmentId, secrets);
      onImported();
    } catch {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="card max-w-lg w-full mx-4">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-white">Import Secrets</h3>
          <button
            onClick={onClose}
            className="p-1 text-gray-500 hover:text-white rounded"
          >
            <X size={18} />
          </button>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Format</label>
            <select
              value={format}
              onChange={(e) => setFormat(e.target.value)}
              className="input-field"
            >
              <option value="env">.env / dotenv</option>
              <option value="json">JSON</option>
            </select>
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">
              Paste secrets
            </label>
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder={
                format === 'env'
                  ? 'KEY=value\nANOTHER_KEY=another_value'
                  : '{"KEY": "value", "ANOTHER_KEY": "another_value"}'
              }
              className="input-field font-mono text-sm"
              rows={8}
            />
          </div>
          <div className="flex justify-end gap-3">
            <button onClick={onClose} className="btn-secondary">
              Cancel
            </button>
            <button
              onClick={handleImport}
              className="btn-primary"
              disabled={loading || !text.trim()}
            >
              {loading ? 'Importing...' : 'Import'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
