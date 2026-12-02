import React, { useState, useEffect } from 'react';
import { X, Activity, Clock, Cpu, MessageSquare, Shield, RefreshCw } from 'lucide-react';
import { api } from '../services/api';

export default function ProjectActivityModal({ isOpen, onClose, project }) {
  const [activity, setActivity] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);

  const loadFeed = async () => {
    if (!project?.id) return;
    try {
      setLoading(true);
      const [feed, jobList] = await Promise.all([
        api.getProjectActivity(project.id).catch(() => []),
        api.getProjectJobs(project.id).catch(() => []),
      ]);
      setActivity(feed || []);
      setJobs(jobList || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      loadFeed();
    }
  }, [isOpen, project?.id]);

  if (!isOpen) return null;

  const iconForKind = (kind) => {
    if (kind === 'audit') return <Shield className="h-3.5 w-3.5 text-emerald-400" />;
    if (kind === 'comment') return <MessageSquare className="h-3.5 w-3.5 text-amber-400" />;
    return <Cpu className="h-3.5 w-3.5 text-indigo-400" />;
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm">
      <div className="relative w-full max-w-2xl max-h-[85vh] flex flex-col rounded-2xl bg-[#1e293b] border border-slate-700 shadow-modal overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-700 bg-[#0f172a]">
          <div className="flex items-center space-x-2.5">
            <Activity className="h-4 w-4 text-emerald-400" />
            <div>
              <h2 className="text-sm font-bold text-white">Live Activity &amp; Pipeline Jobs</h2>
              <p className="text-xs text-slate-400">{project?.name}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <button onClick={loadFeed} disabled={loading} className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800">
              <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
            <button onClick={onClose} className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800">
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="p-5 overflow-y-auto space-y-5 flex-1">
          {jobs.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">Recent Pipeline Jobs</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {jobs.slice(0, 4).map((job) => (
                  <div key={job.id} className="p-3 rounded-xl bg-[#0f172a] border border-slate-800 text-xs space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-white">Job #{job.id} &middot; {job.job_type}</span>
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase ${
                        job.status === 'completed'
                          ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                          : job.status === 'failed'
                          ? 'bg-rose-950 text-rose-300 border border-rose-800'
                          : 'bg-indigo-950 text-indigo-300 border border-indigo-800'
                      }`}>
                        {job.status}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span>Stage: {job.current_stage || 'init'}</span>
                      <span className="font-mono">{job.progress_pct}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-400">Chronological Event Timeline</h3>
            {activity.length === 0 ? (
              <div className="p-6 text-center text-xs text-slate-400 rounded-xl bg-[#0f172a] border border-slate-800">
                No activity events recorded for this project yet.
              </div>
            ) : (
              <div className="space-y-2">
                {activity.map((item, idx) => (
                  <div key={idx} className="p-3 rounded-xl bg-[#0f172a] border border-slate-800 flex items-start space-x-3 text-xs">
                    <div className="mt-0.5">{iconForKind(item.kind)}</div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold text-slate-100 truncate">{item.title}</span>
                        <span className="text-[10px] font-mono text-slate-500 shrink-0 flex items-center space-x-1">
                          <Clock className="h-3 w-3" />
                          <span>{item.timestamp ? new Date(item.timestamp).toLocaleString() : 'now'}</span>
                        </span>
                      </div>
                      <div className="text-[11px] text-slate-400 mt-0.5">Actor: {item.actor}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
