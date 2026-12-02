import React, { useState } from 'react';
import { X, Share2, Copy, Check, Link2Off, ExternalLink } from 'lucide-react';
import { notify } from '../../utils/toast';

export default function PrototypeShareModal({
  isOpen,
  onClose,
  projectName,
  shareEnabled,
  shareToken,
  onEnableShare,
  onDisableShare,
}) {
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);

  if (!isOpen) return null;

  const shareUrl = shareToken ? `${window.location.origin}/share/${shareToken}` : '';

  const handleEnable = async () => {
    if (!onEnableShare) return;
    setBusy(true);
    try {
      await onEnableShare();
      notify('Public read-only preview link enabled', 'success');
    } catch (err) {
      notify(err.message || 'Failed to enable share link', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleDisable = async () => {
    if (!onDisableShare) return;
    setBusy(true);
    try {
      await onDisableShare();
      notify('Share link revoked', 'info');
    } catch (err) {
      notify(err.message || 'Failed to revoke share link', 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleCopy = () => {
    if (!shareUrl) return;
    navigator.clipboard.writeText(shareUrl);
    setCopied(true);
    notify('Share link copied to clipboard', 'success');
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-md rounded-2xl bg-[#1e293b] border border-slate-700/80 shadow-modal overflow-hidden text-slate-100">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/80 bg-[#0f172a]">
          <div className="flex items-center space-x-2.5">
            <div className="h-8 w-8 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Share2 className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-white">Share Interactive Prototype</h3>
              <p className="text-xs text-slate-400 truncate max-w-[260px]">{projectName}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="p-6 space-y-4">
          <p className="text-xs text-slate-300 leading-relaxed">
            Anyone with a public preview link can inspect and interact with the prototype screens without logging in. Requirements, source documents, and database credentials stay private.
          </p>

          {shareEnabled && shareUrl ? (
            <div className="space-y-3">
              <div className="flex items-center gap-2">
                <input
                  type="text"
                  readOnly
                  value={shareUrl}
                  className="flex-1 px-3 py-2 rounded-lg bg-[#0f172a] border border-slate-700 text-xs font-mono text-indigo-300 focus:outline-none"
                />
                <button
                  type="button"
                  onClick={handleCopy}
                  className="btn-primary px-3 py-2 rounded-lg text-xs font-semibold inline-flex items-center space-x-1"
                >
                  {copied ? <Check className="h-3.5 w-3.5" /> : <Copy className="h-3.5 w-3.5" />}
                  <span>{copied ? 'Copied' : 'Copy'}</span>
                </button>
              </div>

              <div className="flex items-center justify-between pt-2">
                <a
                  href={shareUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center space-x-1.5 text-xs text-indigo-400 hover:text-indigo-300 font-semibold"
                >
                  <ExternalLink className="h-3.5 w-3.5" />
                  <span>Open Preview</span>
                </a>
                <button
                  type="button"
                  disabled={busy}
                  onClick={handleDisable}
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg border border-rose-800 bg-rose-950/60 hover:bg-rose-900 text-rose-200 text-xs font-semibold"
                >
                  <Link2Off className="h-3.5 w-3.5" />
                  <span>{busy ? 'Revoking...' : 'Revoke Link'}</span>
                </button>
              </div>
            </div>
          ) : (
            <button
              type="button"
              disabled={busy}
              onClick={handleEnable}
              className="btn-primary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
            >
              <Share2 className="h-3.5 w-3.5" />
              <span>{busy ? 'Generating Link...' : 'Generate Public Preview Link'}</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
