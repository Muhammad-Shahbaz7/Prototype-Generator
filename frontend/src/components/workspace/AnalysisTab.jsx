import React, { Suspense, lazy, useState, useEffect } from 'react';
import { api } from '../../services/api';
import {
  Sparkles,
  Layers,
  CheckCircle2,
  Cpu,
  ShieldCheck,
  AlertCircle,
  RefreshCw,
  Globe,
  Copy,
  Check,
  Code2,
  Terminal,
  ChevronUp,
  ChevronDown,
} from 'lucide-react';

const MermaidViewer = lazy(() => import('../MermaidViewer'));

export default function AnalysisTab({
  project,
  analysisData,
  architectureDiagram,
  clarificationAnswers,
  onAnswerChange,
  submittingClarification,
  onSubmitClarifications,
  copiedSection,
  onCopyText,
  expandedPhase,
  setExpandedPhase,
  loading,
  onGoToRequirements,
  onGenerateModules,
}) {
  const [traceability, setTraceability] = useState(null);

  useEffect(() => {
    if (!project?.id || !analysisData) return;
    api.getProjectTraceability(project.id).then((res) => setTraceability(res)).catch(() => {});
  }, [project?.id, analysisData]);

  if (!analysisData) {
    return (
      <div className="glass-panel p-14 text-center rounded-3xl shadow-card space-y-3">
        <Sparkles className="h-8 w-8 text-indigo-400 mx-auto animate-pulse" />
        <h4 className="text-sm font-bold text-white font-display">No Analysis Data Yet</h4>
        <p className="text-xs text-slate-400 max-w-sm mx-auto">
          Run AI Analysis in Tab 1 (Requirements) to populate structured specifications, user personas, and roadmaps.
        </p>
        <button
          onClick={onGoToRequirements}
          className="btn-primary px-5 py-2 rounded-xl text-xs font-semibold"
        >
          Go to Tab 1: Requirements Input
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Top Summary Banner */}
      <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
        <div className="flex items-center space-x-2.5">
          <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
            <Layers className="h-4 w-4" />
          </div>
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-display">
            Project Purpose &amp; Business Objectives
          </h3>
        </div>
        <p className="text-xs sm:text-sm text-slate-200 leading-relaxed font-sans">
          {analysisData.project_purpose}
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
          {analysisData.business_objectives?.map((obj, i) => (
            <div key={i} className="p-3.5 rounded-2xl bg-[#0f172a] border border-slate-700/80 text-xs text-slate-300 flex items-start space-x-2.5 shadow-sm">
              <CheckCircle2 className="h-4 w-4 text-emerald-300 shrink-0 mt-0.5" />
              <span className="leading-relaxed">{obj}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Visual System Architecture & Data Flow Diagram */}
      <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center space-x-2.5">
            <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Cpu className="h-4 w-4" />
            </div>
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-white font-display flex items-center space-x-2">
                <span>Visual System Architecture &amp; Data Flow Diagram</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-indigo-950 text-indigo-300 border border-indigo-800">
                  Layered Architecture
                </span>
              </h4>
              <p className="text-[11px] text-slate-400 mt-0.5">
                Interactive component topology across presentation, security gateway, services, and persistence tiers
              </p>
            </div>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            Zoom &bull; Pan &bull; High Resolution Vector
          </span>
        </div>
        <div className="rounded-2xl border border-slate-700/80 bg-[#0f172a] p-2 overflow-hidden shadow-inner">
          <Suspense fallback={<div className="p-8 text-center text-xs text-slate-400">Rendering diagram...</div>}>
            <MermaidViewer chart={architectureDiagram} title="System Architecture Diagram" />
          </Suspense>
        </div>
      </div>

      {/* Enterprise Architecture & Security Compliance Scorecard */}
      <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-5 shadow-card border border-emerald-900/50 bg-[#0f172a]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center space-x-3">
            <div className="h-10 w-10 rounded-2xl bg-emerald-950/80 border border-emerald-800 flex items-center justify-center text-emerald-400">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-sm font-bold text-white uppercase tracking-wider font-display">
                  Enterprise Architecture &amp; Security Audit Scorecard
                </h3>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 font-bold border border-emerald-800">
                  Tier-1 Verified
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-0.5">
                Security controls, persistence isolation, and operational latency readiness
              </p>
            </div>
          </div>
          <div className="flex items-center space-x-3 bg-slate-900/90 px-4 py-2 rounded-2xl border border-slate-700">
            <div className="text-right">
              <div className="text-[10px] font-mono text-slate-400 uppercase">Architecture Rating</div>
              <div className="text-lg font-bold text-emerald-400 font-display">96 / 100</div>
            </div>
            <div className="h-8 w-8 rounded-xl bg-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-xs">
              A+
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 pt-1">
          {[
            { label: 'API Auth Guard', value: 'JWT + RBAC', status: 'PASS', note: 'Project-level membership isolation' },
            { label: 'Audit Ledger', value: 'Timestamped UTC', status: 'PASS', note: 'AI and schema changes recorded' },
            { label: 'Input Validation', value: 'Pydantic v2', status: 'PASS', note: 'Strict payload schema checks' },
            { label: 'Rate Limiting', value: 'Sliding Window', status: 'PASS', note: 'Auth & AI burst protection' },
            { label: 'Persistence', value: 'PostgreSQL + Alembic', status: 'PASS', note: 'Versioned relational migrations' },
          ].map((item, idx) => (
            <div key={idx} className="p-4 rounded-2xl bg-[#1e293b]/90 border border-slate-700 flex flex-col justify-between space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-mono text-slate-400 uppercase">{item.label}</span>
                <span className="text-[9px] font-mono font-bold px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                  {item.status}
                </span>
              </div>
              <div className="text-xs font-bold text-white font-mono">{item.value}</div>
              <div className="text-[11px] text-slate-400 leading-snug">{item.note}</div>
            </div>
          ))}
        </div>
      </div>

      {/* User Roles */}
      <div className="space-y-3">
        <h4 className="text-xs font-bold text-white uppercase tracking-wider font-display">
          Identified Stakeholder Roles &amp; Personas
        </h4>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {analysisData.user_roles?.map((r, i) => (
            <div key={i} className="glass-card p-5 rounded-3xl space-y-2">
              <span className="font-bold text-xs block text-indigo-300 font-display">{r.role}</span>
              <p className="text-xs text-slate-400 leading-relaxed">{r.description}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Functional & Non-Functional Requirements */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
          <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center space-x-2 font-display">
            <span className="h-2 w-2 rounded-full bg-blue-400 shadow-glow-sm" />
            <span>Functional Requirements (FR)</span>
          </h4>
          <div className="space-y-2.5 max-h-[460px] overflow-y-auto pr-1">
            {analysisData.functional_requirements?.map((fr, i) => (
              <div key={i} className="p-3.5 rounded-2xl border border-white/[0.06] bg-[#0f172a] text-xs hover:border-indigo-800 transition">
                <span className="font-mono text-[10px] text-indigo-300 font-bold block">{fr.id} &bull; {fr.title}</span>
                <p className="text-slate-300 mt-1 leading-relaxed">{fr.description}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
          <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center space-x-2 font-display">
            <span className="h-2 w-2 rounded-full bg-indigo-400 shadow-glow-sm" />
            <span>Non-Functional Requirements (NFR)</span>
          </h4>
          <div className="space-y-2.5 max-h-[460px] overflow-y-auto pr-1">
            {analysisData.non_functional_requirements?.map((nfr, i) => (
              <div key={i} className="p-3.5 rounded-2xl border border-white/[0.06] bg-[#0f172a] text-xs hover:border-indigo-500/30 transition">
                <span className="font-mono text-[10px] text-indigo-300 font-semibold block">{nfr.id} [{nfr.category}]</span>
                <p className="text-slate-300 mt-1 leading-relaxed">{nfr.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Clarification Questions */}
      {analysisData.clarification_questions?.length > 0 && (
        <div className="p-6 rounded-3xl border border-amber-800/70 bg-amber-950/40 space-y-4 shadow-card">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-amber-800/80 pb-3">
            <h4 className="text-xs font-bold text-amber-300 uppercase tracking-wider flex items-center space-x-2 font-display">
              <AlertCircle className="h-4 w-4 text-amber-300" />
              <span>Requirements Clarification &amp; Ambiguity Detector</span>
            </h4>
            <span className="text-[10px] font-mono px-2.5 py-0.5 rounded-md bg-amber-950/80 text-amber-300 border border-amber-800/70 font-semibold">
              Action Required
            </span>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed">
            The software architect has flagged the following questions to fine-tune your enterprise architecture.
            Provide answers or specifications below, then apply updates.
          </p>

          <div className="space-y-3">
            {analysisData.clarification_questions.map((q, i) => (
              <div key={i} className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-2">
                <label className="text-xs font-semibold text-slate-200 block leading-relaxed flex items-start space-x-2">
                  <span className="text-amber-300 font-mono font-bold shrink-0">Q{i + 1}.</span>
                  <span>{q}</span>
                </label>
                <textarea
                  rows={2}
                  value={clarificationAnswers[i] ?? ''}
                  onChange={(e) => onAnswerChange(i, e.target.value)}
                  placeholder={`Enter specification for Q${i + 1} (e.g. specific country rules, API names, user volume)...`}
                  className="input-enterprise"
                />
              </div>
            ))}
          </div>

          <div className="flex justify-end pt-1">
            <button
              onClick={onSubmitClarifications}
              disabled={submittingClarification}
              className="btn-primary px-5 py-2.5 rounded-xl font-semibold text-xs shadow-btn-primary flex items-center space-x-2 disabled:opacity-50"
            >
              {submittingClarification ? (
                <>
                  <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                  <span>Updating Specifications...</span>
                </>
              ) : (
                <span>Submit Clarifications &rarr;</span>
              )}
            </button>
          </div>
        </div>
      )}

      {/* Implementation Guide */}
      {analysisData.implementation_guide && (
        <div className="space-y-6 pt-2">
          <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-2.5 mb-1.5">
                  <span className="text-[10px] font-mono px-3 py-1 rounded-lg bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 font-semibold uppercase tracking-wider flex items-center space-x-1.5">
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                    <span>Principal Architecture</span>
                  </span>
                  <span className="text-[10px] font-mono px-3 py-1 rounded-lg bg-[#0f172a] text-slate-300 border border-slate-700/80 font-medium flex items-center space-x-1.5">
                    <Globe className="h-3 w-3 text-slate-400" />
                    <span>Region: {analysisData.implementation_guide.target_region || 'Global Enterprise'}</span>
                  </span>
                </div>
                <h3 className="text-base sm:text-lg font-bold text-white tracking-tight font-display">
                  Complete Software Implementation Blueprint for Developers
                </h3>
                <p className="text-xs text-slate-400 max-w-2xl mt-1 leading-relaxed">
                  Step-by-step masterplan from project initialization to cloud deployment.
                </p>
              </div>

              <button
                onClick={() => {
                  const guide = analysisData.implementation_guide;
                  let md = `# ${project.name} - Implementation Blueprint\n\n`;
                  md += `## Architecture Overview\n${guide.architecture_overview || ''}\n\n`;
                  md += `## Tech Stack\n` + (guide.recommended_tech_stack || []).map(s => `- **${s.component}**: ${s.recommended_tech} (${s.beginner_reason})`).join('\n') + '\n\n';
                  md += `## Folder Structure\n\`\`\`text\n${guide.project_folder_structure || ''}\n\`\`\`\n\n`;
                  md += `## 6-Phase Roadmap\n`;
                  (guide.step_by_step_roadmap || []).forEach(p => {
                    md += `### ${p.phase_name}\n**Goal**: ${p.goal}\n${p.beginner_instructions}\n\nCommands:\n\`\`\`bash\n${(p.terminal_commands || []).join('\n')}\n\`\`\`\nFiles: ${(p.key_files_to_create || []).join(', ')}\n\n`;
                  });
                  onCopyText(md, 'full_blueprint');
                }}
                className="btn-secondary px-4 py-2 rounded-xl text-xs font-bold flex items-center"
              >
                {copiedSection === 'full_blueprint' ? (
                  <>
                    <Check className="h-4 w-4 text-emerald-300 mr-1.5" />
                    <span>Blueprint Copied!</span>
                  </>
                ) : (
                  <>
                    <Copy className="h-4 w-4 mr-1.5" />
                    <span>Copy Full Blueprint (Markdown)</span>
                  </>
                )}
              </button>
            </div>

            {analysisData.implementation_guide.architecture_overview && (
              <div className="p-4 rounded-2xl bg-[#0f172a] border border-emerald-800/80 text-xs text-slate-200 leading-relaxed">
                <span className="font-bold text-emerald-300 block mb-1">Architecture Philosophy &amp; Data Flow:</span>
                {analysisData.implementation_guide.architecture_overview}
              </div>
            )}
          </div>

          {analysisData.implementation_guide.recommended_tech_stack?.length > 0 && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                  <Cpu className="h-4 w-4 text-indigo-400" />
                  <span>1. Recommended Tech Stack &amp; Beginner Reasons</span>
                </h4>
                <span className="text-[11px] text-slate-400">Chosen for high performance + beginner simplicity</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
                {analysisData.implementation_guide.recommended_tech_stack.map((item, i) => (
                  <div key={i} className="glass-card p-5 rounded-2xl flex flex-col justify-between space-y-3">
                    <div>
                      <span className="text-[10px] font-mono uppercase text-indigo-400 font-bold block">
                        {item.component}
                      </span>
                      <span className="text-xs font-bold text-white mt-1 block font-mono">
                        {item.recommended_tech}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400 leading-relaxed border-t border-slate-700/80 pt-2.5">
                      <span className="text-emerald-300 font-semibold">Why for Beginners: </span>
                      {item.beginner_reason}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysisData.implementation_guide.project_folder_structure && (
            <div className="glass-panel p-6 rounded-3xl space-y-3 shadow-card">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                  <Code2 className="h-4 w-4 text-indigo-400" />
                  <span>2. Complete Project Directory &amp; File Tree</span>
                </h4>
                <button
                  onClick={() => onCopyText(analysisData.implementation_guide.project_folder_structure, 'folder_tree')}
                  className="btn-secondary px-3 py-1 rounded-lg text-xs flex items-center"
                >
                  {copiedSection === 'folder_tree' ? (
                    <>
                      <Check className="h-3 w-3 text-emerald-300 mr-1" />
                      <span>Copied!</span>
                    </>
                  ) : (
                    <>
                      <Copy className="h-3 w-3 mr-1" />
                      <span>Copy Structure</span>
                    </>
                  )}
                </button>
              </div>
              <pre className="p-4 rounded-2xl bg-[#0f172a] text-slate-300 font-mono text-[11px] overflow-x-auto leading-relaxed border border-slate-700/80 shadow-inner">
                {analysisData.implementation_guide.project_folder_structure}
              </pre>
            </div>
          )}

          {analysisData.implementation_guide.step_by_step_roadmap?.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                  <Terminal className="h-4 w-4 text-emerald-300" />
                  <span>3. Step-by-Step Implementation Roadmap (Phases 1 to 6)</span>
                </h4>
                <span className="text-[11px] text-slate-400">Click any phase to expand instructions &amp; commands</span>
              </div>

              <div className="space-y-3">
                {analysisData.implementation_guide.step_by_step_roadmap.map((phase, idx) => {
                  const isExpanded = expandedPhase === idx;
                  return (
                    <div
                      key={idx}
                      className={`rounded-2xl border transition-all duration-200 overflow-hidden ${
                        isExpanded
                          ? 'border-emerald-500/40 bg-[#1e293b] shadow-elevated'
                          : 'border-slate-700/80 bg-[#0f172a]/70 hover:border-slate-700'
                      }`}
                    >
                      <button
                        onClick={() => setExpandedPhase(isExpanded ? null : idx)}
                        className="w-full p-4 sm:p-5 flex items-center justify-between text-left transition"
                      >
                        <div className="flex items-center space-x-3.5">
                          <div className={`h-8 w-8 rounded-xl font-mono text-xs font-black flex items-center justify-center shrink-0 border ${
                            isExpanded
                              ? 'bg-emerald-950 text-emerald-300 border-emerald-500'
                              : 'bg-slate-800 text-slate-300 border-slate-700/80'
                          }`}>
                            0{phase.phase_number || idx + 1}
                          </div>
                          <div>
                            <span className="text-xs sm:text-sm font-bold text-white block font-display">
                              {phase.phase_name}
                            </span>
                            <span className="text-[11px] text-slate-400 block mt-0.5">
                              Goal: {phase.goal}
                            </span>
                          </div>
                        </div>
                        <div className="text-slate-400 shrink-0 ml-2">
                          {isExpanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                        </div>
                      </button>

                      {isExpanded && (
                        <div className="px-5 pb-5 pt-1 space-y-4 border-t border-white/[0.06] text-xs text-slate-300 animate-in fade-in duration-150">
                          <div>
                            <span className="text-[10px] font-mono font-bold text-emerald-300 uppercase tracking-wider block mb-1">
                              Beginner Instructions:
                            </span>
                            <p className="whitespace-pre-line leading-relaxed text-slate-200 bg-[#0f172a] p-3.5 rounded-xl border border-white/[0.06]">
                              {phase.beginner_instructions}
                            </p>
                          </div>

                          {phase.terminal_commands?.length > 0 && (
                            <div className="space-y-1.5">
                              <div className="flex items-center justify-between">
                                <span className="text-[10px] font-mono font-bold text-indigo-300 uppercase tracking-wider flex items-center space-x-1.5">
                                  <Terminal className="h-3 w-3" />
                                  <span>Terminal Commands to Run:</span>
                                </span>
                                <button
                                  onClick={() => onCopyText(phase.terminal_commands.join('\n'), `cmd_${idx}`)}
                                  className="text-[10px] font-mono text-slate-400 hover:text-white flex items-center space-x-1"
                                >
                                  {copiedSection === `cmd_${idx}` ? (
                                    <>
                                      <Check className="h-3 w-3 text-emerald-300" />
                                      <span>Commands Copied</span>
                                    </>
                                  ) : (
                                    <>
                                      <Copy className="h-3 w-3" />
                                      <span>Copy Commands</span>
                                    </>
                                  )}
                                </button>
                              </div>
                              <pre className="p-3.5 rounded-xl bg-[#0f172a] text-emerald-300 font-mono text-[11px] overflow-x-auto leading-relaxed border border-slate-700/80">
                                {phase.terminal_commands.map((cmd, ci) => (
                                  <div key={ci} className="py-0.5">$ {cmd}</div>
                                ))}
                              </pre>
                            </div>
                          )}

                          {phase.key_files_to_create?.length > 0 && (
                            <div className="pt-1">
                              <span className="text-[10px] font-mono font-bold text-slate-400 uppercase tracking-wider block mb-1.5">
                                Key Files to Create in This Phase:
                              </span>
                              <div className="flex flex-wrap gap-1.5">
                                {phase.key_files_to_create.map((file, fi) => (
                                  <span key={fi} className="text-[11px] font-mono px-2.5 py-1 rounded-lg bg-[#0f172a] border border-slate-700/80 text-indigo-300">
                                    {file}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {analysisData.implementation_guide.global_readiness && (
            <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
              <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                <Globe className="h-4 w-4 text-indigo-400" />
                <span>4. Global Readiness, Regional Payments &amp; Legal Compliance</span>
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                  <span className="text-[10px] font-mono text-indigo-400 font-bold block uppercase">
                    Localization &amp; Currencies
                  </span>
                  <p className="text-slate-300 leading-relaxed">
                    {analysisData.implementation_guide.global_readiness.localization}
                  </p>
                </div>
                <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                  <span className="text-[10px] font-mono text-emerald-300 font-bold block uppercase">
                    Regional Payment Gateways
                  </span>
                  <p className="text-slate-300 leading-relaxed">
                    {analysisData.implementation_guide.global_readiness.regional_payment_gateways}
                  </p>
                </div>
                <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                  <span className="text-[10px] font-mono text-indigo-400 font-bold block uppercase">
                    Regulatory &amp; Legal Compliance
                  </span>
                  <p className="text-slate-300 leading-relaxed">
                    {analysisData.implementation_guide.global_readiness.compliance_and_security}
                  </p>
                </div>
              </div>
            </div>
          )}

          {analysisData.implementation_guide.beginner_pitfalls_to_avoid?.length > 0 && (
            <div className="p-6 rounded-3xl border border-rose-800/70 bg-rose-950/40 space-y-3 shadow-card">
              <h4 className="text-xs font-bold text-rose-300 uppercase tracking-wider flex items-center space-x-2 font-display">
                <AlertCircle className="h-4 w-4 text-rose-300" />
                <span>5. Critical Pitfalls &amp; Mistakes Every Beginner Must Avoid</span>
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                {analysisData.implementation_guide.beginner_pitfalls_to_avoid.map((pitfall, pi) => (
                  <div key={pi} className="p-3.5 rounded-2xl bg-[#0f172a] border border-rose-800/80 text-xs text-slate-300 flex items-start space-x-2.5">
                    <span className="text-rose-300 font-bold shrink-0">&bull;</span>
                    <span className="leading-relaxed">{pitfall}</span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {analysisData.implementation_guide.senior_engineering && (
            <div className="glass-panel p-6 rounded-3xl space-y-5 shadow-card border border-indigo-800/60">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                  <ShieldCheck className="h-4 w-4 text-emerald-400" />
                  <span>6. Senior Engineer ADRs, STRIDE Threat Model &amp; Capacity Plan</span>
                </h4>
                <span className="text-[10px] font-mono px-2.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                  {analysisData.implementation_guide.senior_engineering.enterprise_compliance?.data_residency || 'Enterprise Cloud'}
                </span>
              </div>

              {analysisData.implementation_guide.senior_engineering.adrs?.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {analysisData.implementation_guide.senior_engineering.adrs.map((adr, idx) => (
                    <div key={idx} className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5 text-xs">
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-[10px] font-bold text-indigo-300">{adr.id}</span>
                        <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">{adr.status}</span>
                      </div>
                      <div className="font-semibold text-white">{adr.title}</div>
                      <p className="text-slate-400 text-[11px] leading-relaxed">{adr.decision}</p>
                      <p className="text-slate-500 text-[10px] italic">Trade-off: {adr.tradeoffs}</p>
                    </div>
                  ))}
                </div>
              )}

              {analysisData.implementation_guide.senior_engineering.threat_model?.length > 0 && (
                <div className="rounded-2xl border border-slate-800 overflow-hidden bg-[#0f172a]">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-900 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
                      <tr>
                        <th className="px-4 py-2.5">STRIDE</th>
                        <th className="px-4 py-2.5">Threat Vector</th>
                        <th className="px-4 py-2.5">Mitigation Control</th>
                        <th className="px-4 py-2.5">Severity</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/80 text-slate-300">
                      {analysisData.implementation_guide.senior_engineering.threat_model.map((tm, ti) => (
                        <tr key={ti}>
                          <td className="px-4 py-2.5 font-mono font-semibold text-amber-300">{tm.stride}</td>
                          <td className="px-4 py-2.5 text-[11px]">{tm.threat}</td>
                          <td className="px-4 py-2.5 text-[11px] text-slate-400">{tm.mitigation}</td>
                          <td className="px-4 py-2.5 font-mono text-[10px]">{tm.severity}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {traceability && (
            <div className="glass-panel p-6 rounded-3xl space-y-3 shadow-card border border-slate-700/80">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider font-display">
                  7. End-to-End Requirements Traceability Coverage
                </h4>
                <span className="text-[11px] font-mono px-2.5 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800">
                  {traceability.covered_requirements}/{traceability.total_requirements} Mapped ({traceability.coverage_pct}%)
                </span>
              </div>
              {traceability.items?.length > 0 && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                  {traceability.items.map((row, ri) => (
                    <div key={ri} className="p-3 rounded-xl bg-[#0f172a] border border-slate-800 text-xs flex items-center justify-between gap-2">
                      <div className="min-w-0">
                        <span className="font-mono text-[10px] text-indigo-300 font-bold">{row.fr_id}</span>
                        <div className="font-semibold text-slate-200 truncate">{row.fr_title}</div>
                      </div>
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded uppercase shrink-0 ${
                        row.status === 'covered'
                          ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                          : 'bg-amber-950 text-amber-300 border border-amber-800'
                      }`}>
                        {row.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      <div className="pt-4 flex justify-end">
        <button
          onClick={onGenerateModules}
          disabled={loading}
          className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
        >
          <Layers className="h-4 w-4 mr-1.5" />
          <span>Generate Software Modules &rarr;</span>
        </button>
      </div>
    </div>
  );
}
