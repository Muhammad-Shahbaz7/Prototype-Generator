import React, { useState } from 'react';
import { X, Lock, Mail, User, KeyRound } from 'lucide-react';
import { api } from '../services/api';

export default function AuthModal({ isOpen, onClose, onAuthSuccess, adminExists = false }) {
  const [authMode, setAuthMode] = useState('login'); // 'login' | 'register' | 'forgot' | 'reset'
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [role, setRole] = useState('project_manager');
  const [resetToken, setResetToken] = useState('');
  const [infoMessage, setInfoMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  if (!isOpen) return null;

  const isLogin = authMode === 'login';
  const isRegister = authMode === 'register';

  const switchMode = (mode) => {
    setAuthMode(mode);
    setError('');
    setInfoMessage('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setInfoMessage('');
    setLoading(true);

    try {
      if (authMode === 'login') {
        const data = await api.login(email, password);
        onAuthSuccess(data.user);
        onClose();
      } else if (authMode === 'register') {
        const data = await api.register({
          email,
          password,
          full_name: fullName,
          role,
        });
        onAuthSuccess(data.user);
        onClose();
      } else if (authMode === 'forgot') {
        const res = await api.forgotPassword(email);
        if (res.reset_token) {
          setResetToken(res.reset_token);
          setPassword('');
          setAuthMode('reset');
          setInfoMessage('Reset token issued in local dev mode. Enter your new password below.');
        } else {
          setInfoMessage(res.message || 'Check your email for reset instructions.');
        }
      } else if (authMode === 'reset') {
        const res = await api.resetPassword(resetToken, password);
        setPassword('');
        setResetToken('');
        setAuthMode('login');
        setInfoMessage(res.message || 'Password updated. Sign in with your new password.');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const titleByMode = {
    login: 'Sign In to ProtoGen',
    register: 'Create Account',
    forgot: 'Reset Your Password',
    reset: 'Set New Password',
  };

  const submitLabelByMode = {
    login: 'Sign In',
    register: 'Create Account',
    forgot: 'Request Reset Token',
    reset: 'Confirm New Password',
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-md rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 shadow-modal">
        <div className="flex items-center justify-between pb-4 border-b border-slate-100 dark:border-slate-800">
          <div>
            <h2 className="text-sm font-semibold text-slate-900 dark:text-white tracking-tight">
              {titleByMode[authMode]}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Access your software workspace
            </p>
          </div>
          <button 
            onClick={onClose} 
            className="p-1 rounded text-slate-400 hover:text-slate-700 dark:hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {error && (
          <div className="mt-3.5 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-700 font-medium">
            {error}
          </div>
        )}

        {infoMessage && (
          <div className="mt-3.5 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-700 font-medium">
            {infoMessage}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-4 space-y-3.5">
          {isRegister && (
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Full Name
              </label>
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
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Email Address
              </label>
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
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Reset Token
              </label>
              <div className="relative">
                <KeyRound className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                <input
                  type="text"
                  required
                  placeholder="Paste password reset token"
                  value={resetToken}
                  onChange={(e) => setResetToken(e.target.value)}
                  className="input-enterprise pl-9 font-mono text-xs"
                />
              </div>
            </div>
          )}

          {authMode !== 'forgot' && (
            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                  {authMode === 'reset' ? 'New Password' : 'Password'}
                </label>
                {isLogin && (
                  <button
                    type="button"
                    onClick={() => switchMode('forgot')}
                    className="text-[11px] text-blue-600 hover:underline font-medium"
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

          {isRegister && (
            <div>
              <div className="flex items-center justify-between mb-1">
                <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                  Role
                </label>
                {adminExists && (
                  <span className="text-[10px] text-slate-400 font-mono">1 Admin Active</span>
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
                    className={`p-2 rounded-lg text-xs font-medium border text-center transition-all ${
                      r.disabled
                        ? 'border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-800 text-slate-400 cursor-not-allowed'
                        : role === r.id
                        ? 'border-blue-600 bg-blue-50 text-blue-700 font-semibold'
                        : 'border-slate-200 dark:border-slate-700 text-slate-600 hover:border-slate-300'
                    }`}
                  >
                    {r.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="pt-2">
            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full py-2.5 rounded-lg text-xs font-semibold shadow-sm"
            >
              {loading ? 'Please wait...' : submitLabelByMode[authMode]}
            </button>
          </div>
        </form>

        <div className="mt-4 pt-4 border-t border-slate-100 dark:border-slate-800 text-center text-xs text-slate-500">
          {isLogin ? (
            <>
              Don't have an account?{' '}
              <button
                type="button"
                onClick={() => switchMode('register')}
                className="text-blue-600 font-semibold hover:underline"
              >
                Create one now
              </button>
            </>
          ) : authMode === 'forgot' ? (
            <div className="flex items-center justify-center space-x-3">
              <button
                type="button"
                onClick={() => switchMode('reset')}
                className="text-blue-600 font-semibold hover:underline"
              >
                I have a reset token
              </button>
              <span>&middot;</span>
              <button
                type="button"
                onClick={() => switchMode('login')}
                className="text-slate-600 dark:text-slate-300 font-semibold hover:underline"
              >
                Back to Sign In
              </button>
            </div>
          ) : (
            <>
              Already have an account?{' '}
              <button
                type="button"
                onClick={() => switchMode('login')}
                className="text-blue-600 font-semibold hover:underline"
              >
                Sign in
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
