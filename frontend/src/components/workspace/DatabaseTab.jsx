import React, { Suspense, lazy } from 'react';
import { Download, Code2, Copy, Check, Terminal, RefreshCw, Layout } from 'lucide-react';
import { notify } from '../../utils/toast';

const MermaidViewer = lazy(() => import('../MermaidViewer'));

export default function DatabaseTab({
  projectId,
  databaseSchema,
  copiedSection,
  onCopyText,
  apiEndpoints,
  selectedApiIndex,
  setSelectedApiIndex,
  apiSandboxLoading,
  apiSandboxResponse,
  setApiSandboxResponse,
  onExecuteApiMock,
  onDownloadSql,
  loading,
  onGeneratePrototype,
}) {
  const currentApiEndpoint = apiEndpoints[selectedApiIndex] || apiEndpoints[0];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h3 className="text-base font-bold text-white tracking-tight font-display">Relational Database &amp; Visual ERD</h3>
          <p className="text-xs text-slate-400">Entity relationship diagram and PostgreSQL DDL definitions</p>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => {
              const btn = document.getElementById('btn-download-erd-png');
              if (btn) {
                btn.click();
              } else {
                notify('ERD diagram is not yet rendered.', 'info');
              }
            }}
            className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-emerald-950/80 border border-emerald-800/70 hover:bg-emerald-900 text-emerald-300 transition flex items-center space-x-1.5 shadow-sm"
          >
            <Download className="h-3.5 w-3.5 text-emerald-300" />
            <span>Download ERD (PNG)</span>
          </button>
          <button
            onClick={() => onDownloadSql(projectId)}
            className="btn-primary flex items-center space-x-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold shadow-btn-primary"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download SQL</span>
          </button>
        </div>
      </div>

      {/* Mermaid ERD Rendering */}
      <div className="space-y-2.5">
        <span className="text-xs font-bold text-white flex items-center space-x-2 font-display">
          <span className="h-2 w-2 rounded-full bg-blue-400 shadow-glow-sm" />
          <span>Visual Entity Relationship Diagram (ERD):</span>
        </span>
        {databaseSchema?.mermaid_erd ? (
          <Suspense fallback={<div className="p-8 text-center text-xs text-slate-400">Rendering ERD...</div>}>
            <MermaidViewer chart={databaseSchema.mermaid_erd} />
          </Suspense>
        ) : (
          <div className="glass-panel p-10 text-center rounded-3xl shadow-card">
            <p className="text-xs text-slate-400">No ERD generated yet. Click &quot;Generate Database Schema&quot;.</p>
          </div>
        )}
      </div>

      {/* SQL DDL Preview */}
      <div className="space-y-2.5">
        <div className="flex items-center justify-between">
          <span className="text-xs font-bold text-white flex items-center space-x-2 font-display">
            <Code2 className="h-4 w-4 text-indigo-400" />
            <span>Generated PostgreSQL DDL:</span>
          </span>
          <button
            onClick={() => onCopyText(databaseSchema?.sql_ddl || '', 'sql_ddl')}
            className="btn-secondary px-3 py-1 rounded-lg text-xs flex items-center"
          >
            {copiedSection === 'sql_ddl' ? (
              <>
                <Check className="h-3 w-3 text-emerald-300 mr-1" />
                <span>SQL Copied</span>
              </>
            ) : (
              <>
                <Copy className="h-3 w-3 mr-1" />
                <span>Copy SQL</span>
              </>
            )}
          </button>
        </div>
        <pre className="p-5 rounded-2xl border border-slate-700/80 bg-[#0f172a] font-mono text-xs text-indigo-300 overflow-x-auto max-h-64 shadow-inner">
          {databaseSchema?.sql_ddl || '-- No SQL script available.'}
        </pre>
      </div>

      {/* Interactive REST API Sandbox */}
      <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card border border-indigo-900/40 bg-[#0f172a]">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
          <div className="flex items-center space-x-2.5">
            <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Terminal className="h-4 w-4" />
            </div>
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-white font-display flex items-center space-x-2">
                <span>Interactive REST API Mock Sandbox &amp; Swagger Tester</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-800">
                  Live Simulated Runtime
                </span>
              </h4>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Execute simulated HTTP calls against the synthesized database schema and modules
              </p>
            </div>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            OpenAPI 3.1 &bull; Base URL: <code className="text-indigo-300">https://api.protogen.internal</code>
          </span>
        </div>

        <div className="flex flex-wrap gap-2">
          {apiEndpoints.map((ep, idx) => (
            <button
              key={idx}
              onClick={() => {
                setSelectedApiIndex(idx);
                setApiSandboxResponse(null);
              }}
              className={`px-3 py-1.5 rounded-xl text-xs font-mono transition-all flex items-center space-x-2 border ${
                selectedApiIndex === idx
                  ? 'bg-indigo-600/20 border-indigo-500 text-white shadow-xs'
                  : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                ep.method === 'GET' ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-blue-950 text-blue-300 border border-blue-800'
              }`}>
                {ep.method}
              </span>
              <span>{ep.endpoint}</span>
            </button>
          ))}
        </div>

        {currentApiEndpoint && (
          <div className="p-4 rounded-2xl bg-[#1e293b]/70 border border-slate-700/80 space-y-3">
            <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
              <div className="flex items-center space-x-2.5 font-mono text-xs overflow-x-auto py-1">
                <span className={`px-2 py-1 rounded-md text-[10px] font-bold ${
                  currentApiEndpoint.method === 'GET' ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-blue-950 text-blue-300 border border-blue-800'
                }`}>
                  {currentApiEndpoint.method}
                </span>
                <span className="text-indigo-300 font-bold">{currentApiEndpoint.endpoint}</span>
                <span className="text-slate-500 hidden sm:inline">&mdash;</span>
                <span className="text-slate-400 text-[11px] font-sans truncate">{currentApiEndpoint.description}</span>
              </div>

              <button
                onClick={onExecuteApiMock}
                disabled={apiSandboxLoading}
                className="btn-primary px-4 py-2 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5 shrink-0"
              >
                {apiSandboxLoading ? (
                  <>
                    <RefreshCw className="h-3.5 w-3.5 animate-spin mr-1" />
                    <span>Executing...</span>
                  </>
                ) : (
                  <>
                    <Terminal className="h-3.5 w-3.5 mr-1" />
                    <span>Send Simulated Request</span>
                  </>
                )}
              </button>
            </div>

            {currentApiEndpoint.requestBody && (
              <div className="space-y-1">
                <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
                  <span>Request JSON Payload:</span>
                  <span className="text-slate-500">application/json</span>
                </div>
                <pre className="p-3 rounded-xl bg-[#0f172a] text-slate-300 font-mono text-[11px] overflow-x-auto border border-slate-800">
                  {JSON.stringify(currentApiEndpoint.requestBody, null, 2)}
                </pre>
              </div>
            )}

            {apiSandboxResponse && (
              <div className="pt-2 space-y-1.5 animate-in fade-in duration-150">
                <div className="flex items-center justify-between text-[11px] font-mono">
                  <div className="flex items-center space-x-2">
                    <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 font-bold">
                      {apiSandboxResponse.status}
                    </span>
                    <span className="text-slate-400">Latency: <strong className="text-emerald-400">{apiSandboxResponse.latency}</strong></span>
                  </div>
                  <span className="text-slate-500 text-[10px]">{apiSandboxResponse.timestamp}</span>
                </div>
                <pre className="p-4 rounded-xl bg-[#0f172a] text-emerald-300 font-mono text-xs overflow-x-auto max-h-56 border border-slate-800 leading-relaxed shadow-inner">
                  {JSON.stringify(apiSandboxResponse.data, null, 2)}
                </pre>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="pt-4 flex justify-end">
        <button
          onClick={onGeneratePrototype}
          disabled={loading}
          className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
        >
          <Layout className="h-4 w-4 mr-1.5" />
          <span>Launch Interactive Prototype Generator &rarr;</span>
        </button>
      </div>
    </div>
  );
}
