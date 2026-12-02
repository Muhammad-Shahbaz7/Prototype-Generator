import React, { useState, useEffect, Suspense, lazy } from 'react';
import {
  FileText,
  Sparkles,
  Layers,
  BookOpen,
  Database,
  Layout,
  Download,
  RefreshCw,
  Users,
  Settings,
  MessageSquare,
  Activity,
} from 'lucide-react';
import { api } from '../services/api';
import AIHistoryModal from '../components/AIHistoryModal';
import ProjectMembersModal from '../components/ProjectMembersModal';
import ProjectSettingsModal from '../components/ProjectSettingsModal';
import ProjectCommentsModal from '../components/ProjectCommentsModal';
import ProjectActivityModal from '../components/ProjectActivityModal';
import RequirementsTab from '../components/workspace/RequirementsTab';
import AnalysisTab from '../components/workspace/AnalysisTab';
import ModulesTab from '../components/workspace/ModulesTab';
import StoriesTab from '../components/workspace/StoriesTab';
import DatabaseTab from '../components/workspace/DatabaseTab';
import ExportsTab from '../components/workspace/ExportsTab';
import { buildArchitectureMermaid, buildApiSandboxEndpoints } from '../utils/projectArtifacts';
import { notify } from '../utils/toast';

const PrototypeViewer = lazy(() => import('../components/PrototypeViewer'));

const VALID_TABS = ['requirements', 'analysis', 'modules', 'stories', 'database', 'prototype', 'exports'];

export default function Workspace({
  project,
  onUpdateProject,
  onDeleteProject,
  currentUser,
  initialTab = 'requirements',
  onTabChange,
}) {
  const safeInitialTab = VALID_TABS.includes(initialTab) ? initialTab : 'requirements';
  const [activeTab, setActiveTabState] = useState(safeInitialTab);
  const [loading, setLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [showAIHistory, setShowAIHistory] = useState(false);
  const [showMembersModal, setShowMembersModal] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [showCommentsModal, setShowCommentsModal] = useState(false);
  const [showActivityModal, setShowActivityModal] = useState(false);
  const [pipelineStep, setPipelineStep] = useState(null);

  // Project state
  const [requirementsText, setRequirementsText] = useState('');
  const [problemStatement, setProblemStatement] = useState('');
  const [targetAudience, setTargetAudience] = useState('');
  const [analysisData, setAnalysisData] = useState(null);
  const [modules, setModules] = useState([]);
  const [userStories, setUserStories] = useState([]);
  const [databaseSchema, setDatabaseSchema] = useState(null);
  const [prototypeData, setPrototypeData] = useState(null);
  const [versions, setVersions] = useState([]);
  const [clarificationAnswers, setClarificationAnswers] = useState({});
  const [submittingClarification, setSubmittingClarification] = useState(false);
  const [copiedSection, setCopiedSection] = useState(null);
  const [expandedPhase, setExpandedPhase] = useState(0);
  const [selectedApiIndex, setSelectedApiIndex] = useState(0);
  const [apiSandboxLoading, setApiSandboxLoading] = useState(false);
  const [apiSandboxResponse, setApiSandboxResponse] = useState(null);

  const setActiveTab = (tabId) => {
    setActiveTabState(tabId);
    if (onTabChange) onTabChange(tabId);
  };

  const canManageProject =
    currentUser?.role === 'admin' ||
    (project && currentUser && project.owner_id === currentUser.id);

  const architectureDiagram = buildArchitectureMermaid(project, modules, requirementsText);
  const apiEndpoints = buildApiSandboxEndpoints(project, modules, databaseSchema);
  const currentApiEndpoint = apiEndpoints[selectedApiIndex] || apiEndpoints[0];

  const handleExecuteApiMock = () => {
    if (!currentApiEndpoint) return;
    setApiSandboxLoading(true);
    setApiSandboxResponse(null);
    setTimeout(() => {
      setApiSandboxLoading(false);
      setApiSandboxResponse({
        status: currentApiEndpoint.mockResponse.status_code === 201 ? '201 Created' : '200 OK',
        latency: `${Math.floor(Math.random() * 25) + 22} ms`,
        timestamp: new Date().toLocaleTimeString(),
        data: currentApiEndpoint.mockResponse,
      });
    }, 450);
  };

  const handleCopyText = (text, sectionId) => {
    navigator.clipboard.writeText(text);
    setCopiedSection(sectionId);
    setTimeout(() => setCopiedSection(null), 2000);
  };

  const loadProjectData = async () => {
    if (!project?.id) return;
    try {
      setLoading(true);
      const req = await api.getRequirements(project.id);
      if (req && req.functional_requirements?.length > 0) {
        setRequirementsText(req.raw_input || '');
        setProblemStatement(req.problem_statement || '');
        setTargetAudience(req.target_audience || '');
        setAnalysisData({
          project_purpose: req.project_purpose || `Enterprise application fulfilling operational specifications for ${project.name}.`,
          business_objectives:
            req.business_objectives?.length > 0
              ? req.business_objectives
              : [
                  `Streamline core domain workflows for ${project.name}`,
                  'Provide secure role-based access for stakeholders',
                  'Reduce administrative turnaround time with automated tracking',
                ],
          user_roles: req.user_roles_identified || [],
          functional_requirements: req.functional_requirements || [],
          non_functional_requirements: req.non_functional_requirements || [],
          business_rules: req.business_rules || [],
          system_constraints: req.system_constraints || [],
          clarification_questions: req.clarification_questions || [],
          implementation_guide: req.implementation_guide || null,
        });
      } else {
        setRequirementsText(req?.raw_input || project.description || '');
        setProblemStatement(req?.problem_statement || '');
        setTargetAudience(req?.target_audience || '');
        setAnalysisData(null);
      }

      const [mods, stories, dbSpec, proto, vers] = await Promise.all([
        api.getModules(project.id),
        api.getUserStories(project.id),
        api.getDatabase(project.id),
        api.getPrototype(project.id),
        api.getVersions(project.id),
      ]);

      setModules(mods || []);
      setUserStories(stories || []);
      setDatabaseSchema(dbSpec);
      setPrototypeData(proto);
      setVersions(vers || []);
    } catch (err) {
      console.error('Error loading project data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (VALID_TABS.includes(initialTab)) {
      setActiveTabState(initialTab);
    }
  }, [initialTab]);

  useEffect(() => {
    setAnalysisData(null);
    setModules([]);
    setUserStories([]);
    setDatabaseSchema(null);
    setPrototypeData(null);
    setVersions([]);
    setClarificationAnswers({});
    setStatusMsg('');
    loadProjectData();
  }, [project?.id]);

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      setStatusMsg(`Parsing document: ${file.name}...`);
      const res = await api.uploadDocument(project.id, file);
      setStatusMsg(res.message);
      const req = await api.getRequirements(project.id);
      setRequirementsText(req.raw_input || '');
    } catch (err) {
      notify(err.message || 'Error uploading document', 'error');
    }
  };

  const handleRunAnalysis = async () => {
    try {
      setLoading(true);
      setStatusMsg('Saving requirements...');
      await api.saveRequirements(project.id, {
        raw_input: requirementsText,
        problem_statement: problemStatement,
        target_audience: targetAudience,
      });

      setStatusMsg('AI Engine analyzing requirements and identifying personas...');
      const result = await api.analyzeRequirements(project.id);
      setAnalysisData(result);
      setStatusMsg('Requirements analysis complete!');
      setActiveTab('analysis');
    } catch (err) {
      notify(err.message || 'Error running requirements analysis', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleRunFullPipeline = async () => {
    try {
      setLoading(true);
      setPipelineStep({ current: 1, total: 5, label: 'Saving requirements & starting SSE stream...' });
      setStatusMsg('Saving requirements & streaming pipeline...');
      await api.saveRequirements(project.id, {
        raw_input: requirementsText,
        problem_statement: problemStatement,
        target_audience: targetAudience,
      });

      await api.runFullPipelineStream(project.id, (evt) => {
        if (evt.step && evt.total) {
          setPipelineStep({
            current: evt.step,
            total: evt.total,
            label: evt.message || `Stage ${evt.stage} (${evt.status})`,
          });
        }
        if (evt.status === 'done') {
          if (evt.stage === 'analysis') setAnalysisData(evt.data);
          if (evt.stage === 'modules') setModules(evt.data || []);
          if (evt.stage === 'stories') setUserStories(evt.data || []);
          if (evt.stage === 'database') setDatabaseSchema(evt.data);
          if (evt.stage === 'prototype') setPrototypeData(evt.data);
        }
      });

      const vers = await api.getVersions(project.id).catch(() => []);
      setVersions(vers || []);
      setStatusMsg('Full 5-step SSE pipeline complete! Prototype is live.');
      notify('Full 5-step pipeline completed via SSE stream', 'success');
      setActiveTab('prototype');
    } catch (err) {
      notify(err.message || 'Pipeline execution failed', 'error');
    } finally {
      setPipelineStep(null);
      setLoading(false);
    }
  };

  const handleAnswerChange = (idx, text) => {
    setClarificationAnswers((prev) => ({ ...prev, [idx]: text }));
  };

  const handleSubmitClarifications = async () => {
    try {
      setSubmittingClarification(true);
      setStatusMsg('AI Principal Architect re-synthesizing specifications with your clarification answers...');
      const res = await api.submitClarifications(project.id, clarificationAnswers);
      setAnalysisData(res);
      setClarificationAnswers({});
      setStatusMsg('Architecture refined by AI according to your clarification answers!');
    } catch (err) {
      notify(err.message || 'Error submitting clarification answers', 'error');
    } finally {
      setSubmittingClarification(false);
    }
  };

  const handleGenerateModules = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI identifying architecture modules and system capabilities...');
      const res = await api.generateModules(project.id);
      setModules(res);
      setStatusMsg('Software modules successfully generated!');
      setActiveTab('modules');
    } catch (err) {
      notify(err.message || 'Error generating modules', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateStories = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI structuring user stories with formal acceptance criteria...');
      const res = await api.generateUserStories(project.id);
      setUserStories(res);
      setStatusMsg('User stories successfully generated!');
      setActiveTab('stories');
    } catch (err) {
      notify(err.message || 'Error generating user stories', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateStory = async (storyId, updates) => {
    try {
      await api.updateUserStory(project.id, storyId, updates);
      setUserStories((prev) =>
        prev.map((s) => (s.id === storyId ? { ...s, ...updates } : s))
      );
      notify('User story updated', 'success');
    } catch (err) {
      notify(err.message || 'Failed to update user story', 'error');
    }
  };

  const handleGenerateDatabase = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI designing relational PostgreSQL schema & visual ERD...');
      const res = await api.generateDatabase(project.id);
      setDatabaseSchema(res);
      setStatusMsg('Database schema & visual ERD successfully generated!');
      setActiveTab('database');
    } catch (err) {
      notify(err.message || 'Error generating database schema', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleGeneratePrototype = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI synthesizing screens, components, and live interactive state...');
      const res = await api.generatePrototype(project.id);
      setPrototypeData(res);
      try {
        const vers = await api.getVersions(project.id);
        setVersions(vers || []);
      } catch (vErr) {
        console.warn('Could not load versions:', vErr);
      }
      setStatusMsg('Interactive prototype generated and deployed into simulator!');
      setActiveTab('prototype');
    } catch (err) {
      notify(err.message || 'Error generating prototype', 'error');
    } finally {
      setLoading(false);
    }
  };

  const handleModifyPrototype = async (instruction) => {
    try {
      setStatusMsg(`Applying modification: "${instruction}"...`);
      const res = await api.modifyPrototype(project.id, instruction);
      setPrototypeData({
        ...prototypeData,
        screens: res.screens,
        version: res.version,
      });
      const vers = await api.getVersions(project.id);
      setVersions(vers);
      setStatusMsg(res.message);
    } catch (err) {
      notify(err.message || 'Error modifying prototype', 'error');
    }
  };

  const handleCompareVersion = async (versionNumber) => {
    try {
      return await api.compareVersion(project.id, versionNumber);
    } catch (err) {
      notify(err.message || 'Error comparing version', 'error');
      return null;
    }
  };

  const handleRestoreVersion = async (versionNumber) => {
    try {
      const res = await api.restoreVersion(project.id, versionNumber);
      setStatusMsg(`Restored version ${versionNumber}.`);
      const [proto, vers] = await Promise.all([
        api.getPrototype(project.id),
        api.getVersions(project.id),
      ]);
      setPrototypeData(proto);
      setVersions(vers);
      return res;
    } catch (err) {
      notify(err.message || 'Error restoring version', 'error');
      return null;
    }
  };

  const handleEnableShare = async () => {
    const res = await api.enablePrototypeShare(project.id);
    setPrototypeData((prev) => ({
      ...(prev || {}),
      share_enabled: res.share_enabled,
      share_token: res.share_token,
    }));
    return res;
  };

  const handleDisableShare = async () => {
    const res = await api.disablePrototypeShare(project.id);
    setPrototypeData((prev) => ({
      ...(prev || {}),
      share_enabled: false,
      share_token: null,
    }));
    return res;
  };

  const handleSaveVisualScreens = async (updatedScreens, summary) => {
    const res = await api.updatePrototypeScreens(project.id, updatedScreens, summary);
    setPrototypeData((prev) => ({
      ...(prev || {}),
      screens: res.screens,
      version: res.version,
      test_suite: res.test_suite,
    }));
    const vers = await api.getVersions(project.id).catch(() => []);
    setVersions(vers || []);
  };

  const tabs = [
    { id: 'requirements', num: '01', label: 'Requirements', icon: FileText },
    { id: 'analysis', num: '02', label: 'Architecture Blueprint', icon: Sparkles },
    { id: 'modules', num: '03', label: 'Modules & Features', icon: Layers },
    { id: 'stories', num: '04', label: 'User Stories', icon: BookOpen },
    { id: 'database', num: '05', label: 'Data Schema & ERD', icon: Database },
    { id: 'prototype', num: '06', label: 'Prototype Studio', icon: Layout },
    { id: 'exports', num: '07', label: 'Deliverables & SRS', icon: Download },
  ];

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Enterprise Project Command Center */}
      <div className="bg-[#1e293b] border border-slate-700/80 rounded-2xl shadow-md overflow-hidden">
        {/* Top Breadcrumb & Metadata Bar */}
        <div className="px-6 py-3 bg-[#0f172a] border-b border-slate-700/80 flex flex-wrap items-center justify-between gap-3 text-xs">
          <div className="flex items-center space-x-2 text-slate-400 font-medium">
            <span>Workspaces</span>
            <span>/</span>
            <span className="text-slate-200 font-semibold">{project.category || 'General'}</span>
            <span>/</span>
            <span className="text-indigo-400 font-semibold truncate max-w-[240px]">{project.name}</span>
          </div>

          <div className="flex items-center space-x-2.5 flex-wrap gap-y-2">
            <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full bg-emerald-950/80 text-emerald-300 border border-emerald-800 font-semibold text-[11px]">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
              <span>{project.status || 'Active Specification'}</span>
            </span>
            <button
              onClick={() => setShowCommentsModal(true)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
            >
              <MessageSquare className="h-3.5 w-3.5 text-amber-400" />
              <span>Review &amp; Sign-Off</span>
            </button>
            <button
              onClick={() => setShowMembersModal(true)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
            >
              <Users className="h-3.5 w-3.5 text-emerald-400" />
              <span>Team Access</span>
            </button>
            {canManageProject && (
              <button
                onClick={() => setShowSettingsModal(true)}
                className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
              >
                <Settings className="h-3.5 w-3.5 text-slate-300" />
                <span>Settings</span>
              </button>
            )}
            <button
              onClick={() => setShowActivityModal(true)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
            >
              <Activity className="h-3.5 w-3.5 text-cyan-400" />
              <span>Activity &amp; Jobs</span>
            </button>
            <button
              onClick={() => setShowAIHistory(true)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
            >
              <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
              <span>Generation History</span>
            </button>
          </div>
        </div>

        {/* Project Title & Executive KPI Ribbon */}
        <div className="p-6 space-y-5">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1.5 max-w-3xl">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-300 bg-indigo-950/80 border border-indigo-800 px-2 py-0.5 rounded">
                  {project.category || 'Enterprise Domain'}
                </span>
                <span className="text-xs text-slate-400">&bull;</span>
                <span className="text-xs text-slate-400 font-medium">Specification Pipeline</span>
              </div>
              <h1 className="text-xl sm:text-2xl font-display font-extrabold text-white tracking-tight">
                {project.name}
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed border-l-2 border-indigo-500 pl-3 mt-2 bg-slate-900/60 py-2 rounded-r">
                {project.description || 'Enterprise requirements-to-prototype synthesis pipeline.'}
              </p>
            </div>

            {statusMsg && (
              <div className="flex items-center space-x-2 px-3.5 py-2 rounded-xl border border-indigo-700/60 bg-indigo-950/80 text-indigo-300 text-xs font-medium shadow-xs">
                <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
                <span>{statusMsg}</span>
              </div>
            )}
          </div>

          {pipelineStep && (
            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-emerald-800/70 space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="font-semibold text-emerald-300">
                  Pipeline Step {pipelineStep.current}/{pipelineStep.total}: {pipelineStep.label}
                </span>
                <span className="font-mono text-emerald-400">
                  {Math.round((pipelineStep.current / pipelineStep.total) * 100)}%
                </span>
              </div>
              <div className="h-1.5 w-full rounded-full bg-slate-800 overflow-hidden">
                <div
                  className="h-full bg-emerald-500 transition-all duration-300"
                  style={{ width: `${(pipelineStep.current / pipelineStep.total) * 100}%` }}
                />
              </div>
            </div>
          )}

          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-3 border-t border-slate-700/60">
            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-indigo-950 text-indigo-400 border border-indigo-800/70 flex items-center justify-center shrink-0">
                <FileText className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Requirements</div>
                <div className="text-xs font-bold text-white truncate">
                  {analysisData ? `${analysisData.functional_requirements?.length || 0} Functional Specs` : 'Ingestion Ready'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-blue-950 text-blue-400 border border-blue-800/70 flex items-center justify-center shrink-0">
                <Layers className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Architecture</div>
                <div className="text-xs font-bold text-white truncate">
                  {modules.length > 0 ? `${modules.length} Core Modules` : 'Pending Synthesis'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-purple-950 text-purple-400 border border-purple-800/70 flex items-center justify-center shrink-0">
                <Database className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Data Schema</div>
                <div className="text-xs font-bold text-white truncate">
                  {databaseSchema?.tables?.length > 0 ? `${databaseSchema.tables.length} Tables (PostgreSQL)` : 'Schema Ready'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-emerald-950 text-emerald-400 border border-emerald-800/70 flex items-center justify-center shrink-0">
                <Layout className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Prototype Studio</div>
                <div className="text-xs font-bold text-white truncate">
                  {prototypeData?.screens?.length > 0 ? `v${prototypeData.version || 1}.0 Interactive Live` : 'Ready to Launch'}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Sub-Navigation Tabs */}
        <div className="px-6 bg-[#0f172a] border-t border-slate-700/80 flex overflow-x-auto gap-1 scrollbar-none">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 py-3 px-3.5 text-xs font-semibold whitespace-nowrap border-b-2 transition-all cursor-pointer ${
                  isActive
                    ? 'border-indigo-500 text-white font-bold bg-[#1e293b] -mb-px'
                    : 'border-transparent text-slate-400 hover:text-white hover:border-slate-600'
                }`}
              >
                <span className={`text-[10px] font-mono px-1.5 py-0.5 rounded font-bold ${
                  isActive ? 'bg-indigo-950 text-indigo-300 border border-indigo-800' : 'bg-slate-800 text-slate-400'
                }`}>
                  {tab.num}
                </span>
                <Icon className="h-4 w-4 shrink-0" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {activeTab === 'requirements' && (
        <RequirementsTab
          requirementsText={requirementsText}
          setRequirementsText={setRequirementsText}
          problemStatement={problemStatement}
          setProblemStatement={setProblemStatement}
          targetAudience={targetAudience}
          setTargetAudience={setTargetAudience}
          loading={loading}
          pipelineRunning={Boolean(pipelineStep)}
          onRunAnalysis={handleRunAnalysis}
          onRunFullPipeline={handleRunFullPipeline}
          onFileUpload={handleFileUpload}
        />
      )}

      {activeTab === 'analysis' && (
        <AnalysisTab
          project={project}
          analysisData={analysisData}
          architectureDiagram={architectureDiagram}
          clarificationAnswers={clarificationAnswers}
          onAnswerChange={handleAnswerChange}
          submittingClarification={submittingClarification}
          onSubmitClarifications={handleSubmitClarifications}
          copiedSection={copiedSection}
          onCopyText={handleCopyText}
          expandedPhase={expandedPhase}
          setExpandedPhase={setExpandedPhase}
          loading={loading}
          onGoToRequirements={() => setActiveTab('requirements')}
          onGenerateModules={handleGenerateModules}
        />
      )}

      {activeTab === 'modules' && (
        <ModulesTab
          projectName={project.name}
          modules={modules}
          loading={loading}
          onGenerateModules={handleGenerateModules}
          onGenerateStories={handleGenerateStories}
        />
      )}

      {activeTab === 'stories' && (
        <StoriesTab
          userStories={userStories}
          loading={loading}
          onGenerateStories={handleGenerateStories}
          onUpdateStory={handleUpdateStory}
          onGenerateDatabase={handleGenerateDatabase}
        />
      )}

      {activeTab === 'database' && (
        <DatabaseTab
          projectId={project.id}
          databaseSchema={databaseSchema}
          copiedSection={copiedSection}
          onCopyText={handleCopyText}
          apiEndpoints={apiEndpoints}
          selectedApiIndex={selectedApiIndex}
          setSelectedApiIndex={setSelectedApiIndex}
          apiSandboxLoading={apiSandboxLoading}
          apiSandboxResponse={apiSandboxResponse}
          setApiSandboxResponse={setApiSandboxResponse}
          onExecuteApiMock={handleExecuteApiMock}
          onDownloadSql={(id) => api.downloadExport(id, 'sql')}
          loading={loading}
          onGeneratePrototype={handleGeneratePrototype}
        />
      )}

      {activeTab === 'prototype' && (
        <Suspense fallback={<div className="glass-panel rounded-3xl p-12 text-center text-xs text-slate-400">Loading Prototype Studio...</div>}>
          <PrototypeViewer
            screens={prototypeData?.screens || []}
            version={prototypeData?.version || 1}
            versions={versions}
            testSuite={prototypeData?.test_suite}
            onModify={handleModifyPrototype}
            onCompareVersion={handleCompareVersion}
            onRestoreVersion={handleRestoreVersion}
            projectId={project.id}
            projectName={project.name}
            userRoles={analysisData?.user_roles || []}
            onGeneratePrototype={handleGeneratePrototype}
            shareEnabled={Boolean(prototypeData?.share_enabled)}
            shareToken={prototypeData?.share_token || null}
            onEnableShare={handleEnableShare}
            onDisableShare={handleDisableShare}
            onSaveVisualScreens={handleSaveVisualScreens}
          />
        </Suspense>
      )}

      {activeTab === 'exports' && (
        <ExportsTab
          projectId={project.id}
          onDownloadExport={(id, type) => api.downloadExport(id, type)}
          onOpenDatabaseTab={() => setActiveTab('database')}
        />
      )}

      <AIHistoryModal
        isOpen={showAIHistory}
        onClose={() => setShowAIHistory(false)}
        projectId={project?.id}
        projectName={project?.name}
      />

      <ProjectMembersModal
        isOpen={showMembersModal}
        onClose={() => setShowMembersModal(false)}
        project={project}
        currentUser={currentUser}
      />

      <ProjectSettingsModal
        isOpen={showSettingsModal}
        onClose={() => setShowSettingsModal(false)}
        project={project}
        onUpdated={onUpdateProject}
        onDeleted={onDeleteProject}
      />

      <ProjectCommentsModal
        isOpen={showCommentsModal}
        onClose={() => setShowCommentsModal(false)}
        project={project}
        currentUser={currentUser}
        onProjectApproved={onUpdateProject}
      />

      <ProjectActivityModal
        isOpen={showActivityModal}
        onClose={() => setShowActivityModal(false)}
        project={project}
      />
    </div>
  );
}
