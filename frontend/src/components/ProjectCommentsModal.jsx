import React, { useState, useEffect } from 'react';
import { X, MessageSquare, CheckCircle2, ShieldCheck, Send, Check } from 'lucide-react';
import { api } from '../services/api';
import { notify } from '../utils/toast';

const SECTIONS = ['general', 'requirements', 'architecture', 'modules', 'stories', 'database', 'prototype'];

export default function ProjectCommentsModal({
  isOpen,
  onClose,
  project,
  currentUser,
  onProjectApproved,
}) {
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [section, setSection] = useState('architecture');
  const [body, setBody] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [approvalNote, setApprovalNote] = useState('');
  const [approving, setApproving] = useState(false);

  const canApprove =
    currentUser?.role === 'admin' ||
    currentUser?.role === 'project_manager' ||
    (project && currentUser && project.owner_id === currentUser.id);

  useEffect(() => {
    if (isOpen && project?.id) {
      loadComments();
    }
  }, [isOpen, project?.id]);

  const loadComments = async () => {
    try {
      setLoading(true);
      const data = await api.getProjectComments(project.id);
      setComments(data || []);
    } catch (err) {
      notify(err.message || 'Failed to load review comments', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleAddComment = async (e) => {
    e.preventDefault();
    if (!body.trim()) return;
    setSubmitting(true);
    try {
      const created = await api.addProjectComment(project.id, section, body.trim());
      setComments((prev) => [created, ...prev]);
      setBody('');
      notify('Review comment posted', 'success');
    } catch (err) {
      notify(err.message || 'Failed to post comment', 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleResolve = async (commentId) => {
    try {
      const updated = await api.toggleCommentResolved(project.id, commentId);
      setComments((prev) => prev.map((c) => (c.id === commentId ? updated : c)));
    } catch (err) {
      notify(err.message || 'Failed to update comment status', 'error');
    }
  };

  const handleApproveSpec = async () => {
    setApproving(true);
    try {
      const updatedProject = await api.approveProjectSpec(project.id, approvalNote.trim());
      if (onProjectApproved) onProjectApproved(updatedProject);
      setApprovalNote('');
      await loadComments();
      notify('Specification formally approved (SPEC_APPROVED)', 'success');
    } catch (err) {
      notify(err.message || 'Failed to approve specification', 'error');
    } finally {
      setApproving(false);
    }
  };

  if (!isOpen || !project) return null;

  const isApproved = project.status === 'spec_approved';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-2xl max-h-[88vh] flex flex-col rounded-2xl bg-[#1e293b] border border-slate-700/80 shadow-modal overflow-hidden text-slate-100">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/80 bg-[#0f172a]">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <MessageSquare className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">Stakeholder Review &amp; Spec Sign-Off</h2>
              <p className="text-xs text-slate-400 truncate max-w-[340px]">{project.name}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-6 space-y-5 overflow-y-auto flex-1">
          {/* Formal Spec Approval Card */}
          <div className={`p-4 rounded-xl border space-y-3 ${
            isApproved
              ? 'bg-emerald-950/40 border-emerald-800/80'
              : 'bg-[#0f172a] border-slate-700/80'
          }`}>
            <div className="flex items-center justify-between gap-2 flex-wrap">
              <div className="flex items-center space-x-2 text-xs font-semibold">
                <ShieldCheck className={`h-4 w-4 ${isApproved ? 'text-emerald-400' : 'text-indigo-400'}`} />
                <span className="text-white">Specification Approval Status:</span>
                <span className={`px-2 py-0.5 rounded-full text-[10px] font-mono uppercase border ${
                  isApproved
                    ? 'bg-emerald-950 text-emerald-300 border-emerald-700'
                    : 'bg-slate-800 text-slate-300 border-slate-700'
                }`}>
                  {project.status}
                </span>
              </div>
            </div>

            {canApprove && !isApproved && (
              <div className="flex flex-col sm:flex-row gap-2">
                <input
                  type="text"
                  placeholder="Optional sign-off note (e.g. Approved for Sprint 1 implementation)"
                  value={approvalNote}
                  onChange={(e) => setApprovalNote(e.target.value)}
                  className="flex-1 px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
                />
                <button
                  type="button"
                  disabled={approving}
                  onClick={handleApproveSpec}
                  className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-semibold inline-flex items-center justify-center space-x-1.5 shrink-0 transition"
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  <span>{approving ? 'Approving...' : 'Approve Specification'}</span>
                </button>
              </div>
            )}
          </div>

          {/* New Comment Form */}
          <form onSubmit={handleAddComment} className="space-y-2.5 p-4 rounded-xl bg-[#0f172a] border border-slate-700/80">
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs font-semibold text-slate-200">Add Review Note</span>
              <select
                value={section}
                onChange={(e) => setSection(e.target.value)}
                className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-700 text-[11px] text-slate-200 capitalize cursor-pointer focus:outline-none"
              >
                {SECTIONS.map((s) => (
                  <option key={s} value={s} className="bg-slate-900 text-white">
                    {s}
                  </option>
                ))}
              </select>
            </div>
            <textarea
              rows={2}
              required
              placeholder="Leave feedback on requirements, ERD tables, or prototype screens..."
              value={body}
              onChange={(e) => setBody(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 resize-none"
            />
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={submitting || !body.trim()}
                className="btn-primary px-4 py-1.5 rounded-lg text-xs font-semibold inline-flex items-center space-x-1.5"
              >
                <Send className="h-3.5 w-3.5" />
                <span>{submitting ? 'Posting...' : 'Post Comment'}</span>
              </button>
            </div>
          </form>

          {/* Comments Feed */}
          <div className="space-y-2.5">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span className="font-semibold uppercase tracking-wider text-[11px]">Review Thread ({comments.length})</span>
              {loading && <span>Loading...</span>}
            </div>

            {comments.length === 0 ? (
              <div className="p-6 rounded-xl bg-[#0f172a] border border-slate-800 text-center text-xs text-slate-400">
                No review comments yet. Start the technical review discussion above.
              </div>
            ) : (
              comments.map((c) => (
                <div
                  key={c.id}
                  className={`p-4 rounded-xl border text-xs space-y-2 ${
                    c.is_resolved
                      ? 'bg-[#0f172a]/50 border-slate-800 opacity-80'
                      : 'bg-[#0f172a] border-slate-700/80'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 flex-wrap">
                    <div className="flex items-center space-x-2">
                      <span className="font-semibold text-white">
                        {c.author?.full_name || c.author?.email || `User #${c.author_id}`}
                      </span>
                      <span className="px-2 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800 text-[10px] font-mono capitalize">
                        {c.section}
                      </span>
                      {c.is_resolved && (
                        <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-mono">
                          Resolved
                        </span>
                      )}
                    </div>
                    <button
                      type="button"
                      onClick={() => handleToggleResolve(c.id)}
                      className="inline-flex items-center space-x-1 text-[11px] text-slate-400 hover:text-emerald-300 transition"
                    >
                      <Check className="h-3 w-3" />
                      <span>{c.is_resolved ? 'Reopen' : 'Resolve'}</span>
                    </button>
                  </div>
                  <p className="text-slate-200 leading-relaxed">{c.body}</p>
                  {c.created_at && (
                    <div className="text-[10px] text-slate-500 font-mono">
                      {new Date(c.created_at).toLocaleString()}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
