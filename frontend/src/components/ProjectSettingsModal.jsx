import React, { useState, useEffect } from 'react';
import { X, Settings, Trash2, AlertTriangle } from 'lucide-react';
import { api } from '../services/api';
import { notify } from '../utils/toast';

const CATEGORIES = [
  'Web Application',
  'SaaS Platform',
  'Healthcare & Clinical Systems',
  'Education & Learning Portals',
  'E-Commerce & Retail',
  'Logistics & Fleet Operations',
  'Fintech & Financial Workflows',
  'Enterprise ERP & Operations',
];

const STATUSES = [
  { value: 'draft', label: 'Draft' },
  { value: 'analyzing', label: 'Analyzing' },
  { value: 'spec_approved', label: 'Spec Approved' },
  { value: 'prototype_ready', label: 'Prototype Ready' },
  { value: 'completed', label: 'Completed' },
];

export default function ProjectSettingsModal({ isOpen, onClose, project, onUpdated, onDeleted }) {
  const [name, setName] = useState('');
  const [category, setCategory] = useState('Web Application');
  const [description, setDescription] = useState('');
  const [status, setStatus] = useState('draft');
  const [saving, setSaving] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (isOpen && project) {
      setName(project.name || '');
      setCategory(project.category || 'Web Application');
      setDescription(project.description || '');
      setStatus(project.status || 'draft');
      setConfirmDelete(false);
    }
  }, [isOpen, project]);

  if (!isOpen || !project) return null;

  const handleSave = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    try {
      const updated = await api.updateProject(project.id, {
        name: name.trim(),
        category,
        description,
        status,
      });
      notify('Project settings updated', 'success');
      if (onUpdated) onUpdated(updated);
      onClose();
    } catch (err) {
      notify(err.message || 'Failed to update project', 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    setDeleting(true);
    try {
      await api.deleteProject(project.id);
      notify(`Project "${project.name}" deleted`, 'success');
      if (onDeleted) onDeleted(project.id);
      onClose();
    } catch (err) {
      notify(err.message || 'Failed to delete project', 'error');
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-lg rounded-2xl bg-[#1e293b] border border-slate-700/80 shadow-modal overflow-hidden text-slate-100">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/80 bg-[#0f172a]">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Settings className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">Project Settings</h2>
              <p className="text-xs text-slate-400 truncate max-w-[280px]">{project.name}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSave} className="p-6 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">Project Title *</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="input-enterprise"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">Category</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="input-enterprise cursor-pointer"
              >
                {CATEGORIES.map((cat) => (
                  <option key={cat} value={cat} className="bg-slate-900 text-white">
                    {cat}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1">Lifecycle Status</label>
              <select
                value={status}
                onChange={(e) => setStatus(e.target.value)}
                className="input-enterprise cursor-pointer"
              >
                {STATUSES.map((s) => (
                  <option key={s.value} value={s.value} className="bg-slate-900 text-white">
                    {s.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">Project Overview</label>
            <textarea
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="input-enterprise resize-none"
            />
          </div>

          <div className="pt-2 flex items-center justify-end space-x-2 border-t border-slate-700/70">
            <button type="button" onClick={onClose} className="btn-secondary px-3.5 py-2 rounded-lg text-xs">
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving || !name.trim()}
              className="btn-primary px-4 py-2 rounded-lg text-xs font-semibold"
            >
              {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </form>

        <div className="px-6 py-4 bg-rose-950/30 border-t border-rose-900/50 space-y-3">
          {!confirmDelete ? (
            <div className="flex items-center justify-between gap-3">
              <div>
                <div className="text-xs font-semibold text-rose-300">Danger Zone</div>
                <div className="text-[11px] text-slate-400">Permanently delete this project and all generated artifacts.</div>
              </div>
              <button
                type="button"
                onClick={() => setConfirmDelete(true)}
                className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg border border-rose-800 bg-rose-950/70 hover:bg-rose-900 text-rose-200 text-xs font-semibold transition"
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span>Delete Project</span>
              </button>
            </div>
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center space-x-2 text-xs text-rose-200">
                <AlertTriangle className="h-4 w-4 text-rose-400 shrink-0" />
                <span>Confirm permanent deletion of <strong>{project.name}</strong>?</span>
              </div>
              <div className="flex items-center space-x-2">
                <button
                  type="button"
                  onClick={() => setConfirmDelete(false)}
                  className="px-3 py-1.5 rounded-lg bg-slate-800 text-slate-200 text-xs font-semibold hover:bg-slate-700"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  disabled={deleting}
                  onClick={handleDelete}
                  className="px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-semibold"
                >
                  {deleting ? 'Deleting...' : 'Confirm Delete'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
