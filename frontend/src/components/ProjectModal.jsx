import React, { useState } from 'react';
import { X, FolderPlus } from 'lucide-react';
import { notify } from '../utils/toast';

export default function ProjectModal({ isOpen, onClose, onCreate }) {
  const [name, setName] = useState('');
  const [category, setCategory] = useState('Web Application');
  const [description, setDescription] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setIsSubmitting(true);
    try {
      await onCreate({ name, category, description });
      setName('');
      setDescription('');
      onClose();
    } catch (err) {
      notify(err.message || 'Error creating project', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  const categories = [
    'Web Application',
    'SaaS Platform',
    'Healthcare & Clinical Systems',
    'Education & Learning Portals',
    'E-Commerce & Retail',
    'Logistics & Fleet Operations',
    'Fintech & Financial Workflows',
    'Enterprise ERP & Operations',
  ];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-lg rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 shadow-modal">
        <div className="flex items-center justify-between pb-4 border-b border-slate-100 dark:border-slate-800">
          <div>
            <h2 className="text-sm font-semibold text-slate-900 dark:text-white">Create New Project</h2>
            <p className="text-xs text-slate-500 mt-0.5">Initialize a requirements &amp; prototype workspace</p>
          </div>
          <button 
            onClick={onClose} 
            className="p-1 rounded text-slate-400 hover:text-slate-700 dark:hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-3.5">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Project Title *
            </label>
            <input
              type="text"
              required
              placeholder="e.g. Telehealth Patient Management Portal"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="input-enterprise"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Category
            </label>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="input-enterprise cursor-pointer"
            >
              {categories.map((cat) => (
                <option key={cat} value={cat} className="bg-white dark:bg-slate-900 text-slate-900 dark:text-white">
                  {cat}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
              Project Overview
            </label>
            <textarea
              rows={3}
              placeholder="Briefly state the goal of this software system..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="input-enterprise resize-none leading-relaxed"
            />
          </div>

          <div className="pt-3 flex items-center justify-end space-x-2 border-t border-slate-100 dark:border-slate-800">
            <button
              type="button"
              onClick={onClose}
              className="btn-secondary px-3.5 py-1.5 rounded-lg text-xs"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting || !name.trim()}
              className="btn-primary px-4 py-1.5 rounded-lg text-xs font-semibold shadow-sm"
            >
              {isSubmitting ? 'Initializing...' : 'Create Project'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
