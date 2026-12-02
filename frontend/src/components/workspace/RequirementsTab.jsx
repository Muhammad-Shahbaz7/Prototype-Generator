import React from 'react';
import { FileText, Sparkles, Upload, ArrowUpRight, Zap } from 'lucide-react';

export default function RequirementsTab({
  requirementsText,
  setRequirementsText,
  problemStatement,
  setProblemStatement,
  targetAudience,
  setTargetAudience,
  loading,
  pipelineRunning,
  onRunAnalysis,
  onRunFullPipeline,
  onFileUpload,
}) {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2 space-y-4">
        <div className="glass-panel rounded-3xl p-6 sm:p-7 space-y-5 shadow-card">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-white flex items-center space-x-2.5 font-display">
              <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
                <FileText className="h-4 w-4" />
              </div>
              <span>Unstructured Requirements Description</span>
            </h3>
            <span className="text-xs text-slate-400 font-mono hidden sm:inline">Plain English or Bullet Points</span>
          </div>

          <textarea
            rows={10}
            placeholder="Enter client vision, user requests, problem description, or draft features. For example: 'We need an enterprise transport management portal where customers can book deliveries, track fleets in real-time, pay invoices, and dispatchers can assign drivers and verify trip logs...'"
            value={requirementsText}
            onChange={(e) => setRequirementsText(e.target.value)}
            className="input-enterprise p-4 leading-relaxed resize-none text-xs"
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Problem Statement (Optional)
              </label>
              <input
                type="text"
                placeholder="e.g. Inefficient manual fleet scheduling and lack of customer tracking"
                value={problemStatement}
                onChange={(e) => setProblemStatement(e.target.value)}
                className="input-enterprise"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Target Audience / Stakeholders (Optional)
              </label>
              <input
                type="text"
                placeholder="e.g. Dispatchers, Drivers, Fleet Managers, End Customers"
                value={targetAudience}
                onChange={(e) => setTargetAudience(e.target.value)}
                className="input-enterprise"
              />
            </div>
          </div>

          <div className="pt-2 flex flex-wrap items-center justify-between gap-3">
            <span className="text-xs text-slate-400 font-mono">
              {requirementsText.length} characters entered
            </span>
            <div className="flex flex-wrap items-center gap-2.5">
              {onRunFullPipeline && (
                <button
                  onClick={onRunFullPipeline}
                  disabled={loading || pipelineRunning || !requirementsText.trim()}
                  className="px-4 py-2.5 rounded-xl font-bold text-xs border border-emerald-700 bg-emerald-950/70 hover:bg-emerald-900/80 text-emerald-200 flex items-center space-x-1.5 transition disabled:opacity-50"
                >
                  <Zap className="h-3.5 w-3.5 text-emerald-400" />
                  <span>{pipelineRunning ? 'Running Full Pipeline...' : 'Run Full 5-Step Pipeline'}</span>
                </button>
              )}
              <button
                onClick={onRunAnalysis}
                disabled={loading || pipelineRunning || !requirementsText.trim()}
                className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
              >
                <Sparkles className="h-4 w-4" />
                <span>{loading ? 'Synthesizing Architecture...' : 'Synthesize Architecture & Requirements \u2192'}</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Right Column: Upload & Inspiration */}
      <div className="space-y-4">
        <div className="glass-panel rounded-3xl p-6 space-y-4 shadow-card">
          <div className="flex items-center space-x-2 text-sm font-bold text-white font-display">
            <Upload className="h-4 w-4 text-indigo-400" />
            <span>Upload Client Specification</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            Upload existing client specification in PDF, DOCX, or TXT format. Text will be parsed and merged.
          </p>

          <label className="border-2 border-dashed border-slate-700/80 hover:border-blue-500/50 rounded-2xl p-7 flex flex-col items-center justify-center cursor-pointer transition-all bg-[#0f172a] hover:bg-slate-900 group">
            <Upload className="h-8 w-8 text-slate-400 group-hover:text-indigo-400 group-hover:scale-105 transition-all mb-2" />
            <span className="text-xs font-semibold text-slate-200 group-hover:text-white">
              Click or drag files here
            </span>
            <span className="text-[10px] text-slate-400 mt-1 font-mono">Supports .pdf, .docx, .txt</span>
            <input
              type="file"
              accept=".pdf,.docx,.doc,.txt,.md"
              onChange={onFileUpload}
              className="hidden"
            />
          </label>
        </div>

        <div className="glass-panel rounded-3xl p-6 space-y-3.5 shadow-card">
          <span className="text-xs font-bold text-white uppercase tracking-wider block font-display">
            Quick Inspiration Templates:
          </span>
          <div className="space-y-2 text-xs">
            <button
              onClick={() => setRequirementsText("Build a Patient Telehealth & Clinic Management Portal. Patients can register, book appointments with specialists, pay consultation fees via Stripe, and attend video visits. Doctors can review patient history, log clinical notes, and send e-prescriptions. Clinic Admins manage staff schedules and insurance billing.")}
              className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
            >
              <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                <span>Clinic &amp; Telehealth Portal</span>
                <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
              </div>
              <p className="text-[11px] text-slate-400 mt-1 truncate">Patients, specialists, appointments &amp; billing</p>
            </button>

            <button
              onClick={() => setRequirementsText("Build a Multi-Tenant Logistics Fleet System. Fleet managers track vehicle GPS status, schedule maintenance, assign drivers to freight delivery routes, and approve fuel expense receipts. Drivers receive route navigation and log delivery receipts on their tablet.")}
              className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
            >
              <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                <span>Logistics &amp; Fleet Tracking</span>
                <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
              </div>
              <p className="text-[11px] text-slate-400 mt-1 truncate">GPS tracking, route dispatch &amp; fuel logs</p>
            </button>

            <button
              onClick={() => setRequirementsText("Build an AI Job Applicant Tracking System (ATS). Recruiters post job requisitions, view ranked applicant resumes, schedule interview scorecards, and send automated offer letters. Candidates track application progress and submit tax forms.")}
              className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
            >
              <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                <span>Talent Hiring &amp; ATS System</span>
                <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
              </div>
              <p className="text-[11px] text-slate-400 mt-1 truncate">Job requisitions, resume scoring &amp; scorecards</p>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
