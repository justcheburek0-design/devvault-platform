import React, { useState } from 'react';
import {
  FolderGit2,
  Plus,
  Edit3,
  Trash2,
  Archive,
  X,
  Users,
  Layers,
  ChevronRight,
  Search,
} from 'lucide-react';
import { api } from '../api/client';
import type { Project } from '../types';

interface ProjectManagerProps {
  projects: Project[];
  organizationId: string;
  onRefresh: () => void;
}

export const ProjectManager: React.FC<ProjectManagerProps> = ({
  projects,
  organizationId,
  onRefresh,
}) => {
  const [showCreate, setShowCreate] = useState(false);
  const [showDelete, setShowDelete] = useState<string | null>(null);
  const [showArchive, setShowArchive] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [name, setName] = useState('');
  const [slug, setSlug] = useState('');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);

  const filtered = projects.filter(
    (p) =>
      search === '' ||
      p.name.toLowerCase().includes(search.toLowerCase()) ||
      p.slug.toLowerCase().includes(search.toLowerCase())
  );

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.createProject(organizationId, { name, slug, description: description || undefined });
      setName('');
      setSlug('');
      setDescription('');
      setShowCreate(false);
      onRefresh();
    } catch {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteProject(id);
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
          <h2 className="text-xl font-bold text-white">Projects</h2>
          <p className="text-sm text-gray-500 mt-1">
            Organize secrets into projects
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus size={16} />
          New Project
        </button>
      </div>

      {/* Search */}
      <div className="relative max-w-md">
        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
        <input
          type="text"
          placeholder="Search projects..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-9 pr-4 py-2 bg-vault-dark border border-vault-border rounded-lg text-sm text-gray-300 placeholder-gray-600 focus:outline-none focus:border-primary-500"
        />
      </div>

      {/* Projects Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((project) => (
          <div
            key={project.id}
            className={`card hover:border-primary-500/30 transition-colors cursor-pointer ${
              project.is_archived ? 'opacity-60' : ''
            }`}
          >
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-purple-900/20 rounded-lg flex items-center justify-center">
                  <FolderGit2 size={18} className="text-purple-400" />
                </div>
                <div>
                  <h3 className="text-sm font-medium text-white flex items-center gap-2">
                    {project.name}
                    {project.is_archived && (
                      <span className="badge badge-yellow text-[10px]">Archived</span>
                    )}
                  </h3>
                  <code className="text-xs text-gray-500">{project.slug}</code>
                </div>
              </div>
              <ChevronRight size={16} className="text-gray-600" />
            </div>

            {project.description && (
              <p className="text-xs text-gray-400 mb-3 line-clamp-2">
                {project.description}
              </p>
            )}

            <div className="flex items-center gap-4 mt-3 pt-3 border-t border-vault-border text-xs text-gray-500">
              <span className="flex items-center gap-1">
                <Users size={12} />
                Members
              </span>
              <span className="flex items-center gap-1">
                <Layers size={12} />
                Environments
              </span>
            </div>

            <div className="flex items-center justify-end gap-1 mt-3">
              <button className="p-1.5 text-gray-500 hover:text-white rounded hover:bg-gray-800">
                <Edit3 size={14} />
              </button>
              <button
                onClick={() => setShowArchive(project.id)}
                className="p-1.5 text-gray-500 hover:text-yellow-400 rounded hover:bg-gray-800"
              >
                <Archive size={14} />
              </button>
              <button
                onClick={() => setShowDelete(project.id)}
                className="p-1.5 text-gray-500 hover:text-red-400 rounded hover:bg-gray-800"
              >
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="card flex flex-col items-center justify-center py-16">
          <FolderGit2 size={48} className="text-gray-700 mb-4" />
          <p className="text-gray-500 mb-4">
            {search ? 'No matching projects' : 'No projects yet'}
          </p>
          {!search && (
            <button
              onClick={() => setShowCreate(true)}
              className="btn-primary flex items-center gap-2"
            >
              <Plus size={16} />
              Create First Project
            </button>
          )}
        </div>
      )}

      {/* Create Modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
          <div className="card max-w-md w-full mx-4">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-white">New Project</h3>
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
                  placeholder="e.g. My Application"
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
                  placeholder="e.g. my-app"
                  className="input-field font-mono"
                  required
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-1">Description</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Optional description"
                  className="input-field"
                  rows={2}
                />
              </div>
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
            <p className="text-white mb-2">Delete this project?</p>
            <p className="text-xs text-gray-500 mb-4">
              All environments and secrets will be permanently removed.
            </p>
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
