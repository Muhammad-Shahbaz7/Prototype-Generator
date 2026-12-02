import React, { useState } from 'react';
import { BookOpen, RefreshCw, Sparkles, CheckCircle2, Database, Edit2, X, Check } from 'lucide-react';

export default function StoriesTab({
  userStories,
  loading,
  onGenerateStories,
  onUpdateStory,
  onGenerateDatabase,
}) {
  const [editingId, setEditingId] = useState(null);
  const [draft, setDraft] = useState({});
  const [saving, setSaving] = useState(false);

  const startEditing = (story) => {
    setEditingId(story.id);
    setDraft({
      title: story.title || '',
      user_role: story.user_role || story.role || '',
      action: story.action || '',
      benefit: story.benefit || '',
      priority: story.priority || 'Medium',
    });
  };

  const handleSave = async (storyId) => {
    if (!onUpdateStory) return;
    setSaving(true);
    try {
      await onUpdateStory(storyId, draft);
      setEditingId(null);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-base font-bold text-white tracking-tight font-display">User Stories &amp; Acceptance Criteria</h3>
          <p className="text-xs text-slate-400">Agile user stories structured with Gherkin acceptance criteria</p>
        </div>
        <button
          onClick={onGenerateStories}
          className="btn-secondary flex items-center space-x-1.5 px-3.5 py-2 rounded-xl text-xs"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          <span>Regenerate Stories</span>
        </button>
      </div>

      {userStories.length === 0 ? (
        <div className="bg-[#1e293b] border border-slate-700/80 rounded-2xl p-10 text-center space-y-4 shadow-xs">
          <div className="h-12 w-12 rounded-2xl bg-blue-950/80 border border-blue-800/80 flex items-center justify-center text-blue-400 mx-auto">
            <BookOpen className="h-6 w-6" />
          </div>
          <div className="space-y-1">
            <h4 className="text-sm font-bold text-white font-display">No Agile User Stories Generated Yet</h4>
            <p className="text-xs text-slate-400 max-w-md mx-auto leading-relaxed">
              Synthesize user stories with acceptance criteria, priority tiers, and story points from your decomposed modules.
            </p>
          </div>
          <button
            onClick={onGenerateStories}
            disabled={loading}
            className="btn-primary px-5 py-2.5 rounded-xl text-xs font-semibold inline-flex items-center space-x-2 cursor-pointer shadow-xs"
          >
            <Sparkles className="h-4 w-4" />
            <span>Generate Agile User Stories with AI</span>
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {userStories.map((s, idx) => {
            const isEditing = editingId === s.id;
            return (
              <div key={s.id || idx} className="glass-card rounded-2xl p-6 space-y-3.5 shadow-xs border border-slate-700/80 bg-[#1e293b]">
                {isEditing ? (
                  <div className="space-y-3">
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                      <input
                        type="text"
                        value={draft.title}
                        onChange={(e) => setDraft({ ...draft, title: e.target.value })}
                        placeholder="Story Title"
                        className="input-enterprise sm:col-span-2"
                      />
                      <select
                        value={draft.priority}
                        onChange={(e) => setDraft({ ...draft, priority: e.target.value })}
                        className="input-enterprise cursor-pointer"
                      >
                        <option value="High" className="bg-slate-900 text-white">High</option>
                        <option value="Medium" className="bg-slate-900 text-white">Medium</option>
                        <option value="Low" className="bg-slate-900 text-white">Low</option>
                      </select>
                    </div>
                    <input
                      type="text"
                      value={draft.user_role}
                      onChange={(e) => setDraft({ ...draft, user_role: e.target.value })}
                      placeholder="User Role"
                      className="input-enterprise"
                    />
                    <input
                      type="text"
                      value={draft.action}
                      onChange={(e) => setDraft({ ...draft, action: e.target.value })}
                      placeholder="I want to..."
                      className="input-enterprise"
                    />
                    <input
                      type="text"
                      value={draft.benefit}
                      onChange={(e) => setDraft({ ...draft, benefit: e.target.value })}
                      placeholder="So that..."
                      className="input-enterprise"
                    />
                    <div className="flex justify-end space-x-2">
                      <button
                        type="button"
                        onClick={() => setEditingId(null)}
                        className="btn-secondary px-3 py-1.5 rounded-lg text-xs inline-flex items-center space-x-1"
                      >
                        <X className="h-3.5 w-3.5" />
                        <span>Cancel</span>
                      </button>
                      <button
                        type="button"
                        disabled={saving}
                        onClick={() => handleSave(s.id)}
                        className="btn-primary px-3.5 py-1.5 rounded-lg text-xs inline-flex items-center space-x-1"
                      >
                        <Check className="h-3.5 w-3.5" />
                        <span>{saving ? 'Saving...' : 'Save Story'}</span>
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <div className="flex items-center space-x-2.5">
                        <span className="font-bold text-sm text-white font-display">{s.title}</span>
                        <span className="text-[10px] font-mono px-2.5 py-0.5 rounded-md bg-indigo-950/80 text-indigo-300 border border-indigo-800 font-semibold">
                          {s.module_name}
                        </span>
                      </div>
                      <div className="flex items-center space-x-2">
                        {s.story_points && (
                          <span className="text-xs font-semibold text-slate-200">{s.story_points} pts</span>
                        )}
                        <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded ${
                          s.priority === 'High'
                            ? 'bg-rose-950/80 text-rose-300 border border-rose-800/80'
                            : s.priority === 'Medium'
                            ? 'bg-amber-950/80 text-amber-300 border border-amber-800/80'
                            : 'bg-slate-800 text-slate-300 border border-slate-700/80'
                        }`}>
                          {s.priority}
                        </span>
                        {s.id && onUpdateStory && (
                          <button
                            type="button"
                            onClick={() => startEditing(s)}
                            title="Edit user story"
                            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
                          >
                            <Edit2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </div>

                    <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/80 text-xs text-slate-200 space-y-1">
                      <p><strong className="text-white">As a</strong> {s.user_role || s.role || 'user'}</p>
                      <p><strong className="text-white">I want to</strong> {s.action}</p>
                      <p><strong className="text-white">So that</strong> {s.benefit}</p>
                    </div>

                    <div>
                      <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider block mb-1.5 font-semibold">
                        Acceptance Criteria (Gherkin):
                      </span>
                      <div className="space-y-1.5">
                        {s.acceptance_criteria?.map((c, i) => (
                          <div key={i} className="flex items-center space-x-2 text-xs text-slate-300">
                            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500 shrink-0" />
                            <span>{c}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </>
                )}
              </div>
            );
          })}
        </div>
      )}

      <div className="pt-4 flex justify-end">
        <button
          onClick={onGenerateDatabase}
          disabled={loading}
          className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
        >
          <Database className="h-4 w-4 mr-1.5" />
          <span>Generate Database Schema &amp; Visual ERD &rarr;</span>
        </button>
      </div>
    </div>
  );
}
