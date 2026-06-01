import React, { useState } from 'react';
import {
  Webhook,
  Plus,
  Trash2,
  CheckCircle2,
  XCircle,
  Clock,
  Search,
  Copy,
} from 'lucide-react';
import { api } from '../api/client';
import type { Webhook as WebhookType } from '../types';

interface WebhookManagerProps {
  webhooks: WebhookType[];
  projectId: string;
  onRefresh: () => void;
}

const AVAILABLE_EVENTS = [
  'secret.created',
  'secret.updated',
  'secret.deleted',
  'secret.revealed',
  'secret.rotated',
  'secret.expired',
  'project.updated',
  'environment.created',
  'environment.deleted',
];

export const WebhookManager: React.FC<WebhookManagerProps> = ({
  webhooks,
  projectId,
  onRefresh,
}) => {
  const [showCreate, setShowCreate] = useState(false);
  const [showDelete, setShowDelete] = useState<string | null>(null);
  const [url, setUrl] = useState('');
  const [selectedEvents, setSelectedEvents] = useState<string[]>(['secret.created']);
  const [secret, setSecret] = useState('');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(false);

  const filtered = webhooks.filter(
    (w) =>
      search === '' ||
      w.url.toLowerCase().includes(search.toLowerCase()) ||
      w.events.some((e) => e.includes(search.toLowerCase()))
  );

  const toggleEvent = (event: string) => {
    setSelectedEvents((prev) =>
      prev.includes(event) ? prev.filter((e) => e !== event) : [...prev, event]
    );
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.createWebhook({
        project_id: projectId,
        url,
        events: selectedEvents,
        secret: secret || undefined,
      });
      setUrl('');
      setSelectedEvents(['secret.created']);
      setSecret('');
      setShowCreate(false);
      onRefresh();
    } catch {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteWebhook(id);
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
          <h2 className="text-xl font-bold text-white">Webhooks</h2>
          <p className="text-sm text-gray-500 mt-1">
            Get notified when secrets change
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus size={16} />
          Add Webhook
        </button>
      </div>

      {/* Search */}
      <div className="relative max-w-md">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
        <input
          type="text"
          placeholder="Search webhooks..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
        />
      </div>

      {/* Webhooks list */}
      <div className="space-y-3">
        {filtered.map((wh) => (
          <div key={wh.id} className="card">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-3">
                <div className="w-10 h-10 bg-indigo-900/20 rounded-lg flex items-center justify-center mt-0.5">
                  <Webhook size={18} className="text-indigo-400" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <code className="text-sm font-mono text-gray-300">
                      {wh.url.length > 60 ? wh.url.substring(0, 60) + '...' : wh.url}
                    </code>
                    <span
                      className={`badge text-[10px] ${
                        wh.is_active ? 'badge-green' : 'badge-red'
                      }`}
                    >
                      {wh.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-2">
                    {wh.events.map((event) => (
                      <span key={event} className="badge badge-blue text-[10px]">
                        {event}
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center gap-3 mt-2 text-xs text-gray-600">
                    <span className="flex items-center gap-1">
                      <Clock size={10} />
                      {wh.last_triggered_at
                        ? `Last triggered: ${new Date(wh.last_triggered_at).toLocaleString()}`
                        : 'Never triggered'}
                    </span>
                  </div>
                </div>
              </div>
              <button
                onClick={() => setShowDelete(wh.id)}
                className="btn-ghost text-red-400 hover:text-red-300"
              >
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="card flex flex-col items-center justify-center py-16 text-gray-500">
          <Webhook size={40} className="mb-3 opacity-30" />
          <p className="text-sm">No webhooks configured</p>
          <p className="text-xs mt-1">Add a webhook to receive event notifications</p>
        </div>
      )}

      {/* Create modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-lg w-full mx-4">
            <h3 className="text-lg font-semibold text-white mb-6">Add Webhook</h3>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">URL</label>
                <input
                  type="url"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://example.com/webhook"
                  className="input-field font-mono text-sm"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1">Signing Secret</label>
                <input
                  type="text"
                  value={secret}
                  onChange={(e) => setSecret(e.target.value)}
                  placeholder="Optional secret for HMAC verification"
                  className="input-field font-mono text-sm"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-2">Events</label>
                <div className="grid grid-cols-2 gap-2">
                  {AVAILABLE_EVENTS.map((event) => (
                    <label
                      key={event}
                      className="flex items-center gap-2 text-sm text-gray-400 cursor-pointer hover:text-white"
                    >
                      <input
                        type="checkbox"
                        checked={selectedEvents.includes(event)}
                        onChange={() => toggleEvent(event)}
                        className="rounded bg-vault-dark border-vault-border"
                      />
                      {event}
                    </label>
                  ))}
                </div>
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

      {/* Delete modal */}
      {showDelete && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-sm w-full mx-4 text-center">
            <p className="text-white mb-4">Delete this webhook?</p>
            <div className="flex justify-center gap-3">
              <button onClick={() => setShowDelete(null)} className="btn-secondary">
                Cancel
              </button>
              <button onClick={() => handleDelete(showDelete)} className="btn-danger">
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
