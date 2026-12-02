import React, { useState, useEffect } from 'react';
import { X, Users, UserPlus, Trash2, ShieldCheck, Mail } from 'lucide-react';
import { api } from '../services/api';

export default function ProjectMembersModal({ isOpen, onClose, project, currentUser }) {
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('developer');
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  const canManage =
    currentUser?.role === 'admin' ||
    (project && currentUser && project.owner_id === currentUser.id);

  useEffect(() => {
    if (isOpen && project?.id) {
      loadMembers();
    }
  }, [isOpen, project?.id]);

  const loadMembers = async () => {
    try {
      setLoading(true);
      setErrorMsg('');
      const data = await api.getProjectMembers(project.id);
      setMembers(data || []);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to load team members');
    } finally {
      setLoading(false);
    }
  };

  const handleAddMember = async (e) => {
    e.preventDefault();
    if (!email.trim()) return;
    setSubmitting(true);
    setErrorMsg('');
    setSuccessMsg('');
    try {
      const added = await api.addProjectMember(project.id, email.trim(), role);
      setMembers((prev) => {
        const exists = prev.some((m) => m.user_id === added.user_id);
        return exists
          ? prev.map((m) => (m.user_id === added.user_id ? added : m))
          : [...prev, added];
      });
      setEmail('');
      setSuccessMsg(`Assigned ${added.user?.email || email.trim()} as ${role.replace('_', ' ')}`);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to add member');
    } finally {
      setSubmitting(false);
    }
  };

  const handleRemoveMember = async (userId) => {
    setErrorMsg('');
    setSuccessMsg('');
    try {
      await api.removeProjectMember(project.id, userId);
      setMembers((prev) => prev.filter((m) => m.user_id !== userId));
      setSuccessMsg('Member removed from project');
    } catch (err) {
      setErrorMsg(err.message || 'Failed to remove member');
    }
  };

  if (!isOpen || !project) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-xl rounded-2xl bg-[#1e293b] border border-slate-700/80 shadow-modal overflow-hidden text-slate-100">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/80 bg-[#0f172a]">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Users className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">Project Team Access</h2>
              <p className="text-xs text-slate-400 truncate max-w-[300px]">{project.name}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-6 space-y-5 max-h-[75vh] overflow-y-auto">
          {errorMsg && (
            <div className="p-3 rounded-xl bg-rose-950/60 border border-rose-800 text-xs text-rose-300">
              {errorMsg}
            </div>
          )}
          {successMsg && (
            <div className="p-3 rounded-xl bg-emerald-950/60 border border-emerald-800 text-xs text-emerald-300">
              {successMsg}
            </div>
          )}

          {canManage && (
            <form onSubmit={handleAddMember} className="space-y-3 p-4 rounded-xl bg-[#0f172a] border border-slate-700/70">
              <div className="flex items-center space-x-2 text-xs font-semibold text-slate-200">
                <UserPlus className="h-3.5 w-3.5 text-indigo-400" />
                <span>Assign Registered User by Email</span>
              </div>
              <div className="flex flex-col sm:flex-row gap-2">
                <div className="relative flex-1">
                  <Mail className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
                  <input
                    type="email"
                    required
                    placeholder="developer@company.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full pl-8 pr-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
                  />
                </div>
                <select
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  className="px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-indigo-500 cursor-pointer"
                >
                  <option value="developer">Developer</option>
                  <option value="project_manager">Project Manager</option>
                </select>
                <button
                  type="submit"
                  disabled={submitting || !email.trim()}
                  className="btn-primary px-4 py-2 rounded-lg text-xs font-semibold whitespace-nowrap"
                >
                  {submitting ? 'Adding...' : 'Assign'}
                </button>
              </div>
            </form>
          )}

          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-400">
              <span className="font-semibold uppercase tracking-wider text-[11px]">Assigned Members ({members.length})</span>
              {loading && <span className="text-[11px]">Loading...</span>}
            </div>

            <div className="rounded-xl border border-slate-700/70 bg-[#0f172a] divide-y divide-slate-800">
              <div className="px-4 py-3 flex items-center justify-between text-xs">
                <div className="flex items-center space-x-2.5">
                  <ShieldCheck className="h-4 w-4 text-emerald-400" />
                  <div>
                    <div className="font-semibold text-white">
                      {project.owner?.full_name || project.owner?.email || `Owner #${project.owner_id}`}
                    </div>
                    {project.owner?.email && (
                      <div className="text-[11px] text-slate-400 font-mono">{project.owner.email}</div>
                    )}
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 text-emerald-300 border border-emerald-800">
                  Owner
                </span>
              </div>

              {members.length === 0 ? (
                <div className="px-4 py-4 text-xs text-slate-400 text-center">
                  No additional team members assigned yet.
                </div>
              ) : (
                members.map((m) => (
                  <div key={m.id} className="px-4 py-3 flex items-center justify-between text-xs">
                    <div>
                      <div className="font-semibold text-white">
                        {m.user?.full_name || m.user?.email || `User #${m.user_id}`}
                      </div>
                      {m.user?.email && (
                        <div className="text-[11px] text-slate-400 font-mono">{m.user.email}</div>
                      )}
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-indigo-950 text-indigo-300 border border-indigo-800 capitalize">
                        {m.role?.replace('_', ' ')}
                      </span>
                      {canManage && (
                        <button
                          onClick={() => handleRemoveMember(m.user_id)}
                          title="Remove member"
                          className="p-1.5 rounded-lg text-slate-400 hover:text-rose-400 hover:bg-rose-950/50 transition"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
