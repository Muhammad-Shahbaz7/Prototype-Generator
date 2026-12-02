import React, { useState, useEffect } from 'react';
import { X, Clock, CheckCircle2, AlertTriangle, Search, Code2, RefreshCw, History } from 'lucide-react';
import { api } from '../services/api';

const PROMPT_TYPE_LABELS = {
  requirement_analysis: { label: 'Requirements' },
  clarification_refinement: { label: 'Clarification' },
  module_generation: { label: 'Modules' },
  user_story_generation: { label: 'User Stories' },
  database_schema_generation: { label: 'Data Schema' },
  prototype_generation: { label: 'Prototype' },
  prototype_modification: { label: 'Modification' },
};

export default function AIHistoryModal({ isOpen, onClose, projectId, projectName }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [search, setSearch] = useState('');
  const [typeFilter, setTypeFilter] = useState('all');
  const [expandedId, setExpandedId] = useState(null);

  useEffect(() => {
    if (isOpen && projectId) {
      loadHistory();
    }
  }, [isOpen, projectId]);

  const loadHistory = async () => {
    try {
      setLoading(true);
      setErrorMsg('');
      const data = await api.getAIHistory(projectId);
      setHistory(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error('Failed to load AI history:', err);
      setErrorMsg(err.message || 'Failed to load audit history');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  const filteredHistory = history.filter((item) => {
    const matchesSearch = !search || 
      (item.instruction && item.instruction.toLowerCase().includes(search.toLowerCase())) ||
      (item.prompt_type && item.prompt_type.toLowerCase().includes(search.toLowerCase())) ||
      (item.model_used && item.model_used.toLowerCase().includes(search.toLowerCase()));

    const matchesType = typeFilter === 'all' || item.prompt_type === typeFilter;
    return matchesSearch && matchesType;
  });

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-4xl max-h-[85vh] rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-modal flex flex-col overflow-hidden">
        {/* Modal Header */}
        <div className="flex items-center justify-between p-5 border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950">
          <div className="flex items-center space-x-3">
            <div className="h-8 w-8 rounded-lg bg-blue-100 dark:bg-blue-900/40 border border-blue-200 dark:border-blue-800 flex items-center justify-center text-blue-700 dark:text-blue-300">
              <History className="h-4 w-4" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-sm font-semibold text-slate-900 dark:text-white">Generation Audit Trail</h3>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200 font-semibold">
                  {history.length} events
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-0.5">
                Timestamped audit log for <strong className="text-slate-800 dark:text-slate-200">{projectName || 'Project'}</strong>
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-1.5">
            <button
              onClick={loadHistory}
              disabled={loading}
              title="Refresh History"
              className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition"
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

        {/* Search & Filter Toolbar */}
        <div className="p-3.5 border-b border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-950/40 flex flex-wrap items-center justify-between gap-2.5">
          <div className="relative flex-1 min-w-[180px]">
            <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
            <input
              type="text"
              placeholder="Search instructions or models..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="input-enterprise pl-8 py-1.5 text-xs"
            />
          </div>

          <div className="flex items-center space-x-1 overflow-x-auto text-xs">
            <button
              onClick={() => setTypeFilter('all')}
              className={`px-2.5 py-1 rounded-md font-semibold transition ${
                typeFilter === 'all'
                  ? 'bg-blue-600 text-white shadow-sm'
                  : 'text-slate-500 hover:text-slate-900'
              }`}
            >
              All
            </button>
            {Object.entries(PROMPT_TYPE_LABELS).map(([key, info]) => (
              <button
                key={key}
                onClick={() => setTypeFilter(key)}
                className={`px-2.5 py-1 rounded-md font-medium transition whitespace-nowrap ${
                  typeFilter === key
                    ? 'bg-blue-600 text-white shadow-sm font-semibold'
                    : 'text-slate-500 hover:text-slate-900'
                }`}
              >
                {info.label}
              </button>
            ))}
          </div>
        </div>

        {/* Modal Body / History List */}
        <div className="flex-1 overflow-y-auto p-5 space-y-3">
          {loading && (
            <div className="py-12 text-center">
              <RefreshCw className="h-6 w-6 text-slate-400 animate-spin mx-auto mb-2" />
              <p className="text-xs text-slate-500">Loading audit history...</p>
            </div>
          )}

          {!loading && errorMsg && (
            <div className="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-xs flex items-center space-x-2">
              <AlertTriangle className="h-4 w-4 shrink-0 text-rose-600" />
              <span>{errorMsg}</span>
            </div>
          )}

          {!loading && !errorMsg && filteredHistory.length === 0 && (
            <div className="py-12 text-center rounded-xl border border-slate-200 p-6">
              <p className="text-xs text-slate-500">No generation events found.</p>
            </div>
          )}

          {!loading && !errorMsg && filteredHistory.map((item) => {
            const typeInfo = PROMPT_TYPE_LABELS[item.prompt_type] || {
              label: item.prompt_type || 'Prompt',
            };
            const isExpanded = expandedId === item.id;
            const dateStr = item.created_at
              ? new Date(item.created_at).toLocaleString()
              : 'Unknown Time';

            const telemetry =
              item.response_payload && typeof item.response_payload === 'object'
                ? item.response_payload.telemetry
                : null;

            return (
              <div
                key={item.id}
                className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 space-y-2.5 shadow-subtle"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center space-x-2">
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                      {typeInfo.label}
                    </span>
                    <span className="flex items-center space-x-1 text-[10px] font-mono text-slate-400">
                      <Clock className="h-3 w-3" />
                      <span>{dateStr}</span>
                    </span>
                  </div>

                  <div className="flex items-center flex-wrap gap-1.5">
                    {telemetry?.latency_ms !== undefined && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-300">
                        {telemetry.latency_ms} ms
                      </span>
                    )}
                    {telemetry?.total_tokens > 0 && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800 text-indigo-700 dark:text-indigo-300">
                        {telemetry.total_tokens} tok
                      </span>
                    )}
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300">
                      {telemetry?.model || item.model_used || 'Heuristic'}
                    </span>
                    <span className="text-[10px] font-semibold text-emerald-700 dark:text-emerald-400 flex items-center space-x-1">
                      <CheckCircle2 className="h-3 w-3" />
                      <span>{item.status || 'success'}</span>
                    </span>
                  </div>
                </div>

                <div className="text-xs text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-800/60 p-3 rounded-lg border border-slate-200 dark:border-slate-700">
                  <span className="text-[10px] font-mono uppercase text-slate-400 block mb-0.5 font-semibold">Instruction:</span>
                  <p className="font-mono text-[11px] text-slate-800 dark:text-slate-200">"{item.instruction}"</p>
                </div>

                {item.response_payload && (
                  <div>
                    <button
                      onClick={() => setExpandedId(isExpanded ? null : item.id)}
                      className="text-[11px] font-semibold text-blue-600 hover:underline flex items-center space-x-1"
                    >
                      <Code2 className="h-3.5 w-3.5" />
                      <span>{isExpanded ? 'Hide Payload' : 'Inspect Output Payload'}</span>
                    </button>
                    {isExpanded && (
                      <pre className="mt-2 text-[10px] font-mono bg-slate-900 text-slate-100 rounded-lg p-3 border border-slate-800 max-h-48 overflow-y-auto whitespace-pre-wrap">
                        {typeof item.response_payload === 'string'
                          ? item.response_payload
                          : JSON.stringify(item.response_payload, null, 2)}
                      </pre>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Modal Footer */}
        <div className="p-3.5 border-t border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 flex items-center justify-between text-xs text-slate-500">
          <span>All generation events are permanently stored with timestamps.</span>
          <button
            onClick={onClose}
            className="btn-secondary px-3.5 py-1.5 rounded-lg text-xs"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
