import React, { useState, useEffect } from 'react';
import { 
  X, 
  ShieldCheck, 
  Users, 
  FolderOpen, 
  Activity, 
  RefreshCw,
  Search,
  Check,
  FileSearch
} from 'lucide-react';
import { api } from '../services/api';
import { notify } from '../utils/toast';

export default function AdminModal({ isOpen, onClose, onRefreshProjects }) {
  const [activeTab, setActiveTab] = useState('users');
  const [users, setUsers] = useState([]);
  const [stats, setStats] = useState(null);
  const [allProjects, setAllProjects] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [auditFilter, setAuditFilter] = useState('');
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [actionMsg, setActionMsg] = useState('');

  useEffect(() => {
    if (isOpen) {
      loadAdminData();
    }
  }, [isOpen]);

  const loadAdminData = async () => {
    try {
      setLoading(true);
      setActionMsg('');
      const [usersData, statsData, projData, auditData] = await Promise.all([
        api.getUsers().catch(() => []),
        api.getSystemStats().catch(() => null),
        api.getProjects('all').catch(() => []),
        api.getAuditLogs().catch(() => []),
      ]);
      setUsers(usersData || []);
      setStats(statsData);
      setAllProjects(projData || []);
      setAuditLogs(auditData || []);
    } catch (err) {
      console.error('Failed to load admin data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    try {
      await api.updateUserRole(userId, newRole);
      setUsers(users.map(u => u.id === userId ? { ...u, role: newRole } : u));
      setActionMsg(`User #${userId} role updated to ${newRole}`);
      setTimeout(() => setActionMsg(''), 3000);
    } catch (err) {
      notify(err.message || 'Failed to update role', 'error');
    }
  };

  const handleToggleStatus = async (userId) => {
    try {
      const updated = await api.toggleUserStatus(userId);
      setUsers(users.map(u => u.id === userId ? { ...u, is_active: updated.is_active } : u));
      setActionMsg(`User #${userId} status changed to ${updated.is_active ? 'Active' : 'Disabled'}`);
      setTimeout(() => setActionMsg(''), 3000);
    } catch (err) {
      notify(err.message || 'Failed to toggle status', 'error');
    }
  };

  if (!isOpen) return null;

  const filteredUsers = users.filter(u => 
    (u.full_name || '').toLowerCase().includes(searchQuery.toLowerCase()) ||
    (u.email || '').toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-4xl max-h-[88vh] flex flex-col rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-modal overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 rounded-lg bg-blue-100 dark:bg-blue-900/40 border border-blue-200 dark:border-blue-800 flex items-center justify-center text-blue-700 dark:text-blue-300">
              <ShieldCheck className="h-4 w-4" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="text-sm font-semibold text-slate-900 dark:text-white">Administrator Console</h2>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-semibold">
                  Root Admin
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                User directory, tenant assignments, and system telemetry
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-1.5">
            <button
              onClick={loadAdminData}
              disabled={loading}
              className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition"
              title="Refresh Data"
            >
              <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex items-center space-x-2 px-6 pt-2.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/40">
          <button
            onClick={() => setActiveTab('users')}
            className={`flex items-center space-x-2 px-3.5 py-2 text-xs font-semibold rounded-t-lg transition-all border-b-2 ${
              activeTab === 'users'
                ? 'border-blue-600 text-blue-600 bg-white dark:bg-slate-850'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Users className="h-3.5 w-3.5" />
            <span>Users ({users.length})</span>
          </button>
          <button
            onClick={() => setActiveTab('all_projects')}
            className={`flex items-center space-x-2 px-3.5 py-2 text-xs font-semibold rounded-t-lg transition-all border-b-2 ${
              activeTab === 'all_projects'
                ? 'border-blue-600 text-blue-600 bg-white dark:bg-slate-850'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <FolderOpen className="h-3.5 w-3.5" />
            <span>All Projects ({allProjects.length})</span>
          </button>
          <button
            onClick={() => setActiveTab('stats')}
            className={`flex items-center space-x-2 px-3.5 py-2 text-xs font-semibold rounded-t-lg transition-all border-b-2 ${
              activeTab === 'stats'
                ? 'border-blue-600 text-blue-600 bg-white dark:bg-slate-850'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Activity className="h-3.5 w-3.5" />
            <span>Telemetry</span>
          </button>
          <button
            onClick={() => setActiveTab('audit')}
            className={`flex items-center space-x-2 px-3.5 py-2 text-xs font-semibold rounded-t-lg transition-all border-b-2 ${
              activeTab === 'audit'
                ? 'border-blue-600 text-blue-600 bg-white dark:bg-slate-850'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <FileSearch className="h-3.5 w-3.5" />
            <span>Audit Logs ({auditLogs.length})</span>
          </button>
        </div>

        {actionMsg && (
          <div className="mx-6 mt-3 px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center space-x-2 animate-in fade-in">
            <Check className="h-3.5 w-3.5 text-emerald-600" />
            <span>{actionMsg}</span>
          </div>
        )}

        {/* Content Area */}
        <div className="p-6 overflow-y-auto flex-1 space-y-4">
          {activeTab === 'users' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-3">
                <div className="relative max-w-xs w-full">
                  <Search className="absolute left-3 top-2 h-3.5 w-3.5 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search users..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="input-enterprise pl-8 py-1.5 text-xs"
                  />
                </div>
                <span className="text-xs text-slate-500 font-mono">
                  {users.length} registered
                </span>
              </div>

              <div className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden bg-white dark:bg-slate-900 shadow-subtle">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 uppercase font-mono text-[10px] border-b border-slate-200 dark:border-slate-800">
                    <tr>
                      <th className="px-4 py-3">User</th>
                      <th className="px-4 py-3">Email</th>
                      <th className="px-4 py-3">Role</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-slate-700 dark:text-slate-300">
                    {filteredUsers.map((u) => (
                      <tr key={u.id} className="hover:bg-slate-50/70 transition">
                        <td className="px-4 py-3">
                          <div className="font-semibold text-slate-900 dark:text-white">{u.full_name || 'No Name'}</div>
                          <div className="text-[10px] text-slate-400 font-mono">ID #{u.id}</div>
                        </td>
                        <td className="px-4 py-3 font-mono text-slate-600 dark:text-slate-400">{u.email}</td>
                        <td className="px-4 py-3">
                          <select
                            value={u.role}
                            onChange={(e) => handleRoleChange(u.id, e.target.value)}
                            className="bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs rounded-md px-2 py-1 text-slate-700 dark:text-slate-300 focus:outline-none cursor-pointer"
                          >
                            <option value="admin">Administrator</option>
                            <option value="project_manager">Project Manager</option>
                            <option value="developer">Developer</option>
                          </select>
                        </td>
                        <td className="px-4 py-3">
                          <span className={`inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-[10px] font-semibold border ${
                            u.is_active 
                              ? 'bg-emerald-50 text-emerald-700 border-emerald-200' 
                              : 'bg-rose-50 text-rose-700 border-rose-200'
                          }`}>
                            <span>{u.is_active ? 'Active' : 'Disabled'}</span>
                          </span>
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button
                            onClick={() => handleToggleStatus(u.id)}
                            className={`px-2.5 py-1 rounded-md text-[11px] font-medium border transition ${
                              u.is_active
                                ? 'border-slate-200 text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                                : 'border-emerald-300 text-emerald-700 hover:bg-emerald-50'
                            }`}
                          >
                            {u.is_active ? 'Deactivate' : 'Activate'}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === 'all_projects' && (
            <div className="space-y-4">
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden bg-white dark:bg-slate-900 shadow-subtle">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 uppercase font-mono text-[10px] border-b border-slate-200 dark:border-slate-800">
                    <tr>
                      <th className="px-4 py-3">Project Title</th>
                      <th className="px-4 py-3">Category</th>
                      <th className="px-4 py-3">Owner</th>
                      <th className="px-4 py-3">Status</th>
                      <th className="px-4 py-3">Created</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-slate-700 dark:text-slate-300">
                    {allProjects.map((p) => (
                      <tr key={p.id} className="hover:bg-slate-50/70 transition">
                        <td className="px-4 py-3 font-semibold text-slate-900 dark:text-white">{p.name}</td>
                        <td className="px-4 py-3 text-slate-500">{p.category}</td>
                        <td className="px-4 py-3 font-mono text-slate-500">User #{p.owner_id}</td>
                        <td className="px-4 py-3">
                          <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-blue-50 text-blue-700 border border-blue-200 uppercase">
                            {p.status}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-slate-400 font-mono text-[11px]">
                          {p.created_at ? new Date(p.created_at).toLocaleDateString() : 'Recent'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === 'stats' && stats && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">Total Users</span>
                  <div className="text-xl font-bold text-slate-900 dark:text-white">{stats.total_users}</div>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">Projects</span>
                  <div className="text-xl font-bold text-slate-900 dark:text-white">{stats.total_projects}</div>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">Prototypes</span>
                  <div className="text-xl font-bold text-slate-900 dark:text-white">{stats.total_prototypes}</div>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">AI Operations</span>
                  <div className="text-xl font-bold text-slate-900 dark:text-white">{stats.total_ai_queries}</div>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">Approved Specs</span>
                  <div className="text-xl font-bold text-emerald-600 dark:text-emerald-400">{stats.approved_specs ?? 0}</div>
                </div>
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 space-y-1 shadow-subtle">
                  <span className="text-[11px] text-slate-500 uppercase font-medium">Shared Previews</span>
                  <div className="text-xl font-bold text-indigo-600 dark:text-indigo-400">{stats.shared_prototypes ?? 0}</div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'audit' && (
            <div className="space-y-4">
              <div className="flex items-center justify-between flex-wrap gap-3">
                <div className="relative max-w-xs w-full">
                  <Search className="absolute left-3 top-2 h-3.5 w-3.5 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Filter by action or email..."
                    value={auditFilter}
                    onChange={(e) => setAuditFilter(e.target.value)}
                    className="input-enterprise pl-8 py-1.5 text-xs"
                  />
                </div>
                <span className="text-xs text-slate-500 font-mono">Immutable Security &amp; Governance Log</span>
              </div>
              <div className="rounded-xl border border-slate-200 dark:border-slate-800 overflow-hidden bg-white dark:bg-slate-900 shadow-subtle">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 dark:bg-slate-800 text-slate-500 uppercase font-mono text-[10px] border-b border-slate-200 dark:border-slate-800">
                    <tr>
                      <th className="px-4 py-3">Timestamp</th>
                      <th className="px-4 py-3">Action</th>
                      <th className="px-4 py-3">Actor</th>
                      <th className="px-4 py-3">Resource</th>
                      <th className="px-4 py-3">IP / Request ID</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800 text-slate-700 dark:text-slate-300">
                    {auditLogs
                      .filter((log) => {
                        const q = auditFilter.trim().toLowerCase();
                        if (!q) return true;
                        return (
                          (log.action || '').toLowerCase().includes(q) ||
                          (log.actor_email || '').toLowerCase().includes(q) ||
                          (log.resource_type || '').toLowerCase().includes(q)
                        );
                      })
                      .map((log) => (
                        <tr key={log.id} className="hover:bg-slate-50/70 transition">
                          <td className="px-4 py-2.5 font-mono text-[11px] text-slate-500">
                            {log.created_at ? new Date(log.created_at).toLocaleString() : ''}
                          </td>
                          <td className="px-4 py-2.5 font-mono font-semibold text-indigo-600 dark:text-indigo-400">
                            {log.action}
                          </td>
                          <td className="px-4 py-2.5 font-mono text-[11px]">{log.actor_email || 'system'}</td>
                          <td className="px-4 py-2.5 text-[11px]">
                            {log.resource_type}{log.resource_id ? ` #${log.resource_id}` : ''}
                          </td>
                          <td className="px-4 py-2.5 font-mono text-[10px] text-slate-400">
                            {log.ip_address || '-'} {log.request_id ? `(${log.request_id})` : ''}
                          </td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
