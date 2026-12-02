import React, { useState } from 'react';
import { Download, GitBranch, Send } from 'lucide-react';
import { api } from '../../services/api';
import { notify } from '../../utils/toast';

export default function ExportsTab({
  projectId,
  onDownloadExport,
  onOpenDatabaseTab,
}) {
  const [githubRepo, setGithubRepo] = useState('');
  const [jiraKey, setJiraKey] = useState('PROTO');
  const [jiraUrl, setJiraUrl] = useState('https://company.atlassian.net');
  const [integrationOutput, setIntegrationOutput] = useState(null);

  const triggerExport = async (type, label) => {
    try {
      await onDownloadExport(projectId, type);
      notify(`${label} downloaded`, 'success');
    } catch (err) {
      notify(err.message || `Failed to export ${label}`, 'error');
    }
  };

  const handleGitHubManifest = async () => {
    if (!githubRepo.trim()) {
      notify('Enter owner/repo (e.g. acme/clinic-portal)', 'warning');
      return;
    }
    try {
      const res = await api.prepareGitHubPush(projectId, { repo_full_name: githubRepo.trim() });
      setIntegrationOutput(res);
      notify(`Prepared GitHub manifest (${res.file_count} files)`, 'success');
    } catch (err) {
      notify(err.message || 'GitHub integration failed', 'error');
    }
  };

  const handleJiraPreview = async () => {
    try {
      const res = await api.syncStoriesToJira(projectId, {
        base_url: jiraUrl.trim() || 'https://company.atlassian.net',
        project_key: jiraKey.trim() || 'PROTO',
      });
      setIntegrationOutput(res);
      notify(`Prepared Jira bulk sync (${res.issue_count} stories)`, 'success');
    } catch (err) {
      notify(err.message || 'Jira sync failed', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-base font-bold text-white tracking-tight font-display">Project Exports &amp; Documentation</h3>
          <p className="text-xs text-slate-400">Download formatted deliverables, source packages, and audit specs</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">Full SRS Document (.md)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Complete IEEE-style Software Requirements Specification document formatted in GitHub markdown.
            </p>
          </div>
          <button
            onClick={() => triggerExport('srs-markdown', 'SRS Markdown')}
            className="btn-primary w-full py-2.5 rounded-xl text-xs font-bold shadow-btn-primary flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export SRS (.md)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">Database DDL (SQL)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Ready-to-execute PostgreSQL relational schema and table constraints.
            </p>
          </div>
          <button
            onClick={() => triggerExport('sql', 'SQL Schema')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export Schema (.sql)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">SRS PDF Report</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Download the Software Requirements Specification in formatted PDF layout.
            </p>
          </div>
          <button
            onClick={() => triggerExport('srs-pdf', 'SRS PDF')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export PDF</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">SRS Microsoft Word (.docx)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Download the requirements document in styled Word format for stakeholder review.
            </p>
          </div>
          <button
            onClick={() => triggerExport('srs-docx', 'SRS DOCX')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export DOCX</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">Production Full-Stack Monorepo (ZIP)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Runnable starter monorepo: FastAPI generated routes, interactive React 18 UI, PostgreSQL init script, and Docker Compose.
            </p>
          </div>
          <button
            onClick={() => triggerExport('prototype-zip', 'Starter Monorepo ZIP')}
            className="btn-primary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2 shadow-btn-primary"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export Production Codebase (.zip)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">Full Project Spec (JSON)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Machine-readable JSON representation of all analyzed entities and modules.
            </p>
          </div>
          <button
            onClick={() => triggerExport('json', 'Project JSON')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export Data (.json)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">OpenAPI 3.1 Specification (.json)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Auto-synthesized OpenAPI 3.1 REST contract generated from relational tables and modules for Swagger or SDK generation.
            </p>
          </div>
          <button
            onClick={() => triggerExport('openapi', 'OpenAPI 3.1 Spec')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export OpenAPI (.json)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">User Stories Backlog (Jira CSV)</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Import-ready CSV backlog with issue keys, priorities, user stories, and acceptance criteria for Jira or Linear.
            </p>
          </div>
          <button
            onClick={() => triggerExport('stories-csv', 'User Stories CSV')}
            className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
          >
            <Download className="h-3.5 w-3.5 mr-1" />
            <span>Export Backlog (.csv)</span>
          </button>
        </div>

        <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
          <div>
            <span className="font-bold text-sm text-white block font-display">Database ERD Diagram</span>
            <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
              Export visual Entity Relationship Diagram in high-resolution PNG or vector SVG format.
            </p>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={() => {
                onOpenDatabaseTab();
                setTimeout(() => {
                  const btn = document.getElementById('btn-download-erd-png');
                  if (btn) btn.click();
                }, 250);
              }}
              className="w-full flex items-center justify-center space-x-1.5 py-2.5 rounded-xl bg-emerald-950/80 hover:bg-emerald-900 border border-emerald-800/70 text-emerald-300 text-xs font-semibold transition shadow-sm"
            >
              <Download className="h-3.5 w-3.5 text-emerald-300" />
              <span>Export PNG</span>
            </button>
            <button
              onClick={() => {
                onOpenDatabaseTab();
                setTimeout(() => {
                  const btn = document.getElementById('btn-download-erd-svg');
                  if (btn) btn.click();
                }, 250);
              }}
              className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5"
            >
              <Download className="h-3.5 w-3.5 text-slate-400" />
              <span>Export SVG</span>
            </button>
          </div>
        </div>
      </div>

      {/* Team & PM Integrations */}
      <div className="glass-card rounded-3xl p-6 space-y-4 shadow-card border border-slate-700/70">
        <div>
          <h4 className="text-sm font-bold text-white font-display">Developer &amp; PM Integrations (GitHub / Jira)</h4>
          <p className="text-xs text-slate-400 mt-1">
            Generate a GitHub monorepo commit manifest or prepare a Jira Cloud bulk story sync payload.
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-800 space-y-2.5">
            <label className="block text-xs font-semibold text-slate-300">GitHub Repository (`owner/repo`)</label>
            <input
              type="text"
              placeholder="acme-org/clinic-portal"
              value={githubRepo}
              onChange={(e) => setGithubRepo(e.target.value)}
              className="input-enterprise text-xs"
            />
            <button
              type="button"
              onClick={handleGitHubManifest}
              className="btn-secondary w-full py-2 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5"
            >
              <GitBranch className="h-3.5 w-3.5" />
              <span>Prepare GitHub Commit Tree</span>
            </button>
          </div>
          <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-800 space-y-2.5">
            <label className="block text-xs font-semibold text-slate-300">Jira Cloud URL &amp; Project Key</label>
            <div className="grid grid-cols-3 gap-2">
              <input
                type="text"
                value={jiraUrl}
                onChange={(e) => setJiraUrl(e.target.value)}
                className="input-enterprise text-xs col-span-2"
                placeholder="https://company.atlassian.net"
              />
              <input
                type="text"
                value={jiraKey}
                onChange={(e) => setJiraKey(e.target.value)}
                className="input-enterprise text-xs uppercase font-mono"
                placeholder="PROTO"
              />
            </div>
            <button
              type="button"
              onClick={handleJiraPreview}
              className="btn-secondary w-full py-2 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5"
            >
              <Send className="h-3.5 w-3.5" />
              <span>Prepare Jira Bulk Issue Sync</span>
            </button>
          </div>
        </div>
        {integrationOutput && (
          <pre className="p-3 rounded-xl bg-[#020617] border border-slate-800 text-[11px] font-mono text-emerald-300 max-h-48 overflow-auto">
            {JSON.stringify(integrationOutput, null, 2)}
          </pre>
        )}
      </div>
    </div>
  );
}
