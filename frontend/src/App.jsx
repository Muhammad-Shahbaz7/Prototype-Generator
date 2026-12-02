import React, { useState, useEffect, Suspense, lazy } from 'react';
import { Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import Navbar from './components/Navbar';
import AuthModal from './components/AuthModal';
import ProjectModal from './components/ProjectModal';
import ProfileModal from './components/ProfileModal';
import ToastContainer from './components/ToastContainer';
import ErrorBoundary from './components/ErrorBoundary';
import Workspace from './pages/Workspace';
import { api } from './services/api';
import { notify } from './utils/toast';

const AdminModal = lazy(() => import('./components/AdminModal'));
const PublicPrototypePage = lazy(() => import('./pages/PublicPrototypePage'));
import {
  Layers,
  CheckCircle2,
  Lock,
  Mail,
  User,
  Plus,
  Code2,
  FolderOpen,
  Sparkles,
  ArrowRight,
  ShieldCheck
} from 'lucide-react';

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const [currentUser, setCurrentUser] = useState(null);
  const [projects, setProjects] = useState([]);
  const [currentProject, setCurrentProject] = useState(null);
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [isProjectOpen, setIsProjectOpen] = useState(false);
  const [isAdminOpen, setIsAdminOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [adminExists, setAdminExists] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [role, setRole] = useState('project_manager');
  const [resetToken, setResetToken] = useState('');
  const [infoMsg, setInfoMsg] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [runtimeConfig, setRuntimeConfig] = useState(null);

  // Initial token verification & admin check
  useEffect(() => {
    document.documentElement.classList.add('dark');
    api.getSystemConfig().then((cfg) => setRuntimeConfig(cfg)).catch(() => {});
    if (location.pathname.startsWith('/share/')) return;

    const verifyUser = async () => {
      if (api.token) {
        try {
          const user = await api.getMe();
          setCurrentUser(user);
          loadUserProjects();
        } catch (err) {
          api.setToken(null);
          setCurrentUser(null);
        }
      }
    };
    verifyUser();
    api.checkAdminExists()
      .then(res => {
        if (res && res.admin_exists) {
          setAdminExists(true);
          setRole('project_manager');
        }
      })
      .catch(() => {});
  }, []);

  const getRouteProjectInfo = () => {
    const match = location.pathname.match(/^\/projects\/(\d+)(?:\/([a-z]+))?/);
    return {
      routeProjectId: match ? Number(match[1]) : null,
      routeTab: match && match[2] ? match[2] : 'requirements',
    };
  };

  const loadUserProjects = async () => {
    try {
      const projs = await api.getProjects('mine');
      const list = projs || [];
      setProjects(list);
      if (list.length > 0) {
        const { routeProjectId, routeTab } = getRouteProjectInfo();
        const matched = routeProjectId ? list.find((p) => p.id === routeProjectId) : null;
        const selected = matched || list[0];
        setCurrentProject(selected);
        if (!matched) {
          navigate(`/projects/${selected.id}/${routeTab}`, { replace: true });
        }
      } else {
        setCurrentProject(null);
        if (location.pathname !== '/') {
          navigate('/', { replace: true });
        }
      }
    } catch (err) {
      console.warn('Error loading user projects:', err);
    }
  };

  const handleLogin = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await api.login(email, password);
      setCurrentUser(res.user);
      await loadUserProjects();
    } catch (err) {
      setErrorMsg(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setInfoMsg('');
    setLoading(true);
    try {
      const res = await api.register({
        email,
        password,
        full_name: fullName,
        role: role
      });
      setCurrentUser(res.user);
      await loadUserProjects();
    } catch (err) {
      setErrorMsg(err.message || 'Registration failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleForgotPassword = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setInfoMsg('');
    setLoading(true);
    try {
      const res = await api.forgotPassword(email);
      if (res.reset_token) {
        setResetToken(res.reset_token);
        setPassword('');
        setAuthMode('reset');
        setInfoMsg('Reset token issued in local dev mode. Choose your new password below.');
      } else {
        setInfoMsg(res.message || 'If an account exists, reset instructions were sent.');
      }
    } catch (err) {
      setErrorMsg(err.message || 'Could not request password reset.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setInfoMsg('');
    setLoading(true);
    try {
      const res = await api.resetPassword(resetToken, password);
      setResetToken('');
      setPassword('');
      setAuthMode('login');
      setInfoMsg(res.message || 'Password updated. Sign in with your new password.');
    } catch (err) {
      setErrorMsg(err.message || 'Could not reset password.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    api.logout();
    setCurrentUser(null);
    setCurrentProject(null);
    setProjects([]);
    navigate('/', { replace: true });
  };

  const handleCreateProject = async (projData) => {
    try {
      const newProj = await api.createProject(projData);
      setProjects([newProj, ...projects]);
      setCurrentProject(newProj);
      setIsProjectOpen(false);
      navigate(`/projects/${newProj.id}/requirements`);
      notify(`Project "${newProj.name}" initialized`, 'success');
    } catch (err) {
      notify(err.message || 'Error creating project', 'error');
    }
  };

  const handleSelectProject = (p) => {
    setCurrentProject(p);
    navigate(`/projects/${p.id}/requirements`);
  };

  const handleDeleteProject = (deletedId) => {
    const remaining = projects.filter((p) => p.id !== deletedId);
    setProjects(remaining);
    if (remaining.length > 0) {
      setCurrentProject(remaining[0]);
      navigate(`/projects/${remaining[0].id}/requirements`, { replace: true });
    } else {
      setCurrentProject(null);
      navigate('/', { replace: true });
    }
  };

  const { routeTab } = getRouteProjectInfo();

  if (location.pathname.startsWith('/share/')) {
    return (
      <>
        <Suspense fallback={<div className="min-h-screen bg-[#0b0f19] text-slate-300 flex items-center justify-center text-xs">Loading preview...</div>}>
          <Routes>
            <Route path="/share/:token" element={<PublicPrototypePage />} />
          </Routes>
        </Suspense>
        <ToastContainer />
      </>
    );
  }

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col selection:bg-indigo-600/30 selection:text-white">
      <Navbar
        currentUser={currentUser}
        currentProject={currentProject}
        projects={projects}
        onSelectProject={handleSelectProject}
        onNewProject={() => setIsProjectOpen(true)}
        onOpenAuth={() => setIsAuthOpen(true)}
        onLogout={handleLogout}
        onOpenAdmin={() => setIsAdminOpen(true)}
        onOpenProfile={() => setIsProfileOpen(true)}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {currentUser ? (
          currentProject ? (
            <ErrorBoundary onReset={loadUserProjects}>
              <Workspace
                project={currentProject}
                currentUser={currentUser}
                initialTab={routeTab}
                onTabChange={(tabId) => {
                  navigate(`/projects/${currentProject.id}/${tabId}`, { replace: true });
                }}
                onUpdateProject={(updated) => {
                  setCurrentProject(updated);
                  setProjects(projects.map(p => p.id === updated.id ? updated : p));
                }}
                onDeleteProject={handleDeleteProject}
              />
            </ErrorBoundary>
          ) : (
            /* Logged in state with no projects */
            <div className="max-w-3xl mx-auto py-12 space-y-8 animate-in fade-in duration-200">
              <div className="text-center space-y-3">
                <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full border border-indigo-200 dark:border-indigo-800 bg-white dark:bg-slate-900 text-xs text-indigo-700 dark:text-indigo-300 font-semibold shadow-xs">
                  <User className="h-3.5 w-3.5 text-indigo-500" />
                  <span>
                    Signed in as <strong className="text-slate-900 dark:text-white">{currentUser.full_name || currentUser.email}</strong>
                  </span>
                </div>
                <h2 className="text-2xl sm:text-3xl font-display font-bold text-slate-900 dark:text-white tracking-tight">
                  Select or Initialize a Project
                </h2>
                <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 max-w-md mx-auto leading-relaxed">
                  {currentUser.role === 'developer'
                    ? 'Inspect data schemas, visual ERDs, user stories, and interactive prototype previews.'
                    : 'Transform unstructured product requirements into architecture specs, user stories, and interactive prototypes.'}
                </p>
              </div>

              {currentUser.role === 'developer' ? (
                /* DEVELOPER ROLE DASHBOARD */
                <div className="glass-panel rounded-3xl p-6 sm:p-8 space-y-6">
                  <div className="flex items-start space-x-4">
                    <div className="h-12 w-12 rounded-2xl bg-gradient-to-br from-indigo-500 to-blue-600 flex items-center justify-center text-white shadow-md shadow-indigo-500/20 shrink-0">
                      <Code2 className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-base font-bold text-slate-900 dark:text-white">Technical Review Workspace</h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        As a Technical Reviewer, you can inspect relational database schemas, review Agile user stories with acceptance criteria, and interact with the deployed prototype.
                      </p>
                    </div>
                  </div>

                  <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                    No active projects assigned yet. Ask a <strong>Project Manager</strong> or <strong>Administrator</strong> to assign your account email (<span className="font-mono">{currentUser.email}</span>) via the project&apos;s <strong>Team Access</strong> panel.
                  </div>

                  <button
                    onClick={loadUserProjects}
                    className="btn-primary px-6 py-2.5 rounded-xl text-xs font-semibold"
                  >
                    Refresh Assigned Projects
                  </button>
                </div>
              ) : (
                /* PM / ADMIN PROJECT CREATION GRID */
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div 
                    onClick={() => setIsProjectOpen(true)}
                    className="glass-card-interactive rounded-3xl p-6 space-y-3.5 group"
                  >
                    <div className="h-12 w-12 rounded-2xl bg-indigo-50 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-800 flex items-center justify-center text-indigo-600 dark:text-indigo-400 group-hover:scale-105 group-hover:bg-indigo-600 group-hover:text-white transition shadow-xs">
                      <Plus className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 transition-colors">
                        Create New Project
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        Start fresh with your own client specification and requirements.
                      </p>
                    </div>
                    <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 inline-flex items-center space-x-1">
                      <span>Open Setup Form</span>
                      <span>&rarr;</span>
                    </span>
                  </div>

                  <div 
                    onClick={() => handleCreateProject(
                      runtimeConfig?.starter_templates?.[0] || {
                        name: 'Enterprise Cloud Workspace',
                        category: 'Enterprise Software',
                        description: 'Multi-role enterprise platform with RBAC, analytics, and automated compliance.',
                      }
                    )}
                    className="glass-card-interactive rounded-3xl p-6 space-y-3.5 group"
                  >
                    <div className="h-12 w-12 rounded-2xl bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800 flex items-center justify-center text-blue-600 dark:text-blue-400 group-hover:scale-105 group-hover:bg-blue-600 group-hover:text-white transition shadow-xs">
                      <FolderOpen className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white group-hover:text-blue-600 transition-colors">
                        Load Logistics Template
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        Quickly explore an enterprise freight logistics workspace.
                      </p>
                    </div>
                    <span className="text-xs font-semibold text-blue-600 dark:text-blue-400 inline-flex items-center space-x-1">
                      <span>Quick Initialize</span>
                      <span>&rarr;</span>
                    </span>
                  </div>
                </div>
              )}
            </div>
          )
        ) : (
          /* AUTH PORTAL */
          <div className="max-w-md mx-auto py-16 space-y-6 animate-in fade-in duration-200">
            <div className="text-center space-y-2">
              <div className="h-14 w-14 rounded-3xl bg-gradient-to-tr from-indigo-600 via-blue-600 to-cyan-400 flex items-center justify-center text-white mx-auto shadow-lg shadow-indigo-500/30">
                <Layers className="h-7 w-7" />
              </div>
              <h1 className="text-2xl font-display font-extrabold text-slate-900 dark:text-white tracking-tight">
                ProtoGen Platform
              </h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Enterprise Requirements-to-Prototype Engine
              </p>
            </div>

            <div className="glass-panel rounded-3xl p-6 sm:p-8 shadow-card space-y-5">
              {/* Tab Switcher */}
              <div className="grid grid-cols-2 p-1 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs">
                <button
                  type="button"
                  onClick={() => { setAuthMode('login'); setErrorMsg(''); setInfoMsg(''); }}
                  className={`py-2 font-bold rounded-lg transition-all ${authMode === 'login' ? 'bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs' : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'}`}
                >
                  Sign In
                </button>
                <button
                  type="button"
                  onClick={() => { setAuthMode('register'); setErrorMsg(''); setInfoMsg(''); }}
                  className={`py-2 font-bold rounded-lg transition-all ${authMode === 'register' ? 'bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs' : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'}`}
                >
                  Create Account
                </button>
              </div>

              {errorMsg && (
                <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-700 font-medium">
                  {errorMsg}
                </div>
              )}

              {infoMsg && (
                <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-700 font-medium">
                  {infoMsg}
                </div>
              )}

              <form
                onSubmit={
                  authMode === 'login'
                    ? handleLogin
                    : authMode === 'register'
                    ? handleRegister
                    : authMode === 'forgot'
                    ? handleForgotPassword
                    : handleResetPassword
                }
                className="space-y-4"
              >
                {authMode === 'register' && (
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Full Name</label>
                    <div className="relative">
                      <User className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                      <input
                        type="text"
                        required
                        placeholder="Enter your full name"
                        value={fullName}
                        onChange={(e) => setFullName(e.target.value)}
                        className="input-enterprise pl-9"
                      />
                    </div>
                  </div>
                )}

                {authMode !== 'reset' && (
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Email Address</label>
                    <div className="relative">
                      <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                      <input
                        type="email"
                        required
                        placeholder="name@company.com"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="input-enterprise pl-9"
                      />
                    </div>
                  </div>
                )}

                {authMode === 'reset' && (
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Reset Token</label>
                    <input
                      type="text"
                      required
                      placeholder="Paste reset token"
                      value={resetToken}
                      onChange={(e) => setResetToken(e.target.value)}
                      className="input-enterprise font-mono text-xs"
                    />
                  </div>
                )}

                {authMode !== 'forgot' && (
                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                        {authMode === 'reset' ? 'New Password' : 'Password'}
                      </label>
                      {authMode === 'login' && (
                        <button
                          type="button"
                          onClick={() => { setAuthMode('forgot'); setErrorMsg(''); setInfoMsg(''); }}
                          className="text-[11px] text-indigo-600 dark:text-indigo-400 hover:underline font-medium"
                        >
                          Forgot password?
                        </button>
                      )}
                    </div>
                    <div className="relative">
                      <Lock className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                      <input
                        type="password"
                        required
                        minLength={6}
                        placeholder="••••••••"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="input-enterprise pl-9"
                      />
                    </div>
                  </div>
                )}

                {authMode === 'register' && (
                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">Account Role</label>
                      {adminExists && (
                        <span className="text-[10px] text-slate-500 font-mono">1 Admin Active</span>
                      )}
                    </div>
                    <div className="grid grid-cols-3 gap-2">
                      {[
                        { id: 'project_manager', label: 'PM' },
                        { id: 'developer', label: 'Developer' },
                        { id: 'admin', label: 'Admin', disabled: adminExists }
                      ].map((r) => (
                        <button
                          key={r.id}
                          type="button"
                          disabled={r.disabled}
                          onClick={() => {
                            if (!r.disabled) setRole(r.id);
                          }}
                          className={`p-2 rounded-xl text-xs font-semibold border text-center transition-all ${
                            r.disabled
                              ? 'border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-900 text-slate-400 cursor-not-allowed'
                              : role === r.id
                              ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-900/40 text-indigo-700 dark:text-indigo-300 shadow-xs'
                              : 'border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-slate-300'
                          }`}
                        >
                          {r.label}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                  className="btn-primary w-full py-2.5 rounded-xl text-xs font-semibold shadow-md"
                >
                  {loading
                    ? 'Please wait...'
                    : authMode === 'login'
                    ? 'Sign In to Studio'
                    : authMode === 'register'
                    ? 'Create Account'
                    : authMode === 'forgot'
                    ? 'Request Reset Token'
                    : 'Reset Password'}
                </button>

                {(authMode === 'forgot' || authMode === 'reset') && (
                  <div className="flex items-center justify-between pt-1 text-[11px] text-slate-500">
                    <button
                      type="button"
                      onClick={() => { setAuthMode(authMode === 'forgot' ? 'reset' : 'forgot'); setErrorMsg(''); }}
                      className="text-indigo-500 hover:underline font-medium"
                    >
                      {authMode === 'forgot' ? 'Have a reset token?' : 'Request a new token'}
                    </button>
                    <button
                      type="button"
                      onClick={() => { setAuthMode('login'); setErrorMsg(''); setInfoMsg(''); }}
                      className="hover:text-slate-300 font-medium"
                    >
                      Back to Sign In
                    </button>
                  </div>
                )}
              </form>
            </div>
          </div>
        )}
      </main>

      <footer className="border-t border-slate-800 bg-[#0f172a] py-4 text-center text-xs text-slate-400 font-medium">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-slate-200 font-semibold">
              {runtimeConfig?.brand_name || 'ProtoGen'} Enterprise Cloud ({runtimeConfig?.data_residency_region || 'Cloud Ready'})
            </span>
          </div>
          <div>
            &copy; {new Date().getFullYear()} {runtimeConfig?.brand_name || 'ProtoGen'}. {runtimeConfig?.brand_tagline || 'Enterprise Requirements-to-Prototype Engine'}.
          </div>
        </div>
      </footer>

      {/* Modals */}
      <Suspense fallback={null}>
        {isAdminOpen && (
          <AdminModal
            isOpen={isAdminOpen}
            onClose={() => setIsAdminOpen(false)}
            onRefreshProjects={loadUserProjects}
          />
        )}
      </Suspense>

      <ProfileModal
        isOpen={isProfileOpen}
        onClose={() => setIsProfileOpen(false)}
        currentUser={currentUser}
        onLogout={() => {
          setIsProfileOpen(false);
          handleLogout();
        }}
        onProfileUpdated={(updated) => {
          setCurrentUser(updated);
        }}
      />

      <ProjectModal
        isOpen={isProjectOpen}
        onClose={() => setIsProjectOpen(false)}
        onCreate={handleCreateProject}
      />

      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        adminExists={adminExists}
        onAuthSuccess={(user) => {
          setCurrentUser(user);
          loadUserProjects();
        }}
      />

      <ToastContainer />
    </div>
  );
}
