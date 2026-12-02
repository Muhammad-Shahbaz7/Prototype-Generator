import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Layers, AlertCircle, ArrowLeft, MessageSquare, Send } from 'lucide-react';
import { api } from '../services/api';
import PrototypeViewer from '../components/PrototypeViewer';
import { notify } from '../utils/toast';

export default function PublicPrototypePage() {
  const { token } = useParams();
  const [data, setData] = useState(null);
  const [comments, setComments] = useState([]);
  const [guestName, setGuestName] = useState('');
  const [feedbackBody, setFeedbackBody] = useState('');
  const [posting, setPosting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        setLoading(true);
        const [protoRes, commentsRes] = await Promise.all([
          api.getSharedPrototype(token),
          api.getSharedPrototypeComments(token).catch(() => []),
        ]);
        if (active) {
          setData(protoRes);
          setComments(commentsRes || []);
        }
      } catch (err) {
        if (active) setError(err.message || 'Shared prototype is unavailable.');
      } finally {
        if (active) setLoading(false);
      }
    };
    if (token) load();
    return () => {
      active = false;
    };
  }, [token]);

  const handleSubmitFeedback = async (e) => {
    e.preventDefault();
    if (!guestName.trim() || !feedbackBody.trim()) return;
    setPosting(true);
    try {
      const created = await api.addSharedPrototypeComment(token, guestName.trim(), feedbackBody.trim());
      setComments((prev) => [created, ...prev]);
      setFeedbackBody('');
      notify('Feedback sent to the project team', 'success');
    } catch (err) {
      notify(err.message || 'Failed to submit feedback', 'error');
    } finally {
      setPosting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 bg-[#0f172a] px-4 sm:px-6 h-16 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-tr from-indigo-500 via-blue-500 to-cyan-400 flex items-center justify-center text-white">
            <Layers className="h-5 w-5" />
          </div>
          <div>
            <div className="font-display font-bold text-sm text-white">
              {data?.project_name || 'ProtoGen Shared Preview'}
            </div>
            <div className="text-[11px] text-slate-400">
              {data?.project_category || 'Read-Only Interactive Prototype'}
            </div>
          </div>
        </div>
        <Link
          to="/"
          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 transition"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          <span>Open Studio</span>
        </Link>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8 space-y-6">
        {loading ? (
          <div className="glass-panel rounded-3xl p-12 text-center text-xs text-slate-400">
            Loading shared prototype...
          </div>
        ) : error ? (
          <div className="max-w-md mx-auto glass-panel rounded-3xl p-8 text-center space-y-3 border border-rose-800/70">
            <AlertCircle className="h-8 w-8 text-rose-400 mx-auto" />
            <h2 className="text-sm font-bold text-white">Preview Link Unavailable</h2>
            <p className="text-xs text-slate-400">{error}</p>
          </div>
        ) : (
          <>
            <PrototypeViewer
              screens={data?.screens || []}
              version={data?.version || 1}
              projectName={data?.project_name || 'Shared Application'}
              testSuite={data?.test_suite}
              readOnly={true}
            />

            <div className="glass-panel rounded-2xl p-6 space-y-4">
              <div className="flex items-center space-x-2 text-xs font-bold text-white uppercase tracking-wider">
                <MessageSquare className="h-4 w-4 text-indigo-400" />
                <span>Stakeholder Feedback</span>
              </div>

              <form onSubmit={handleSubmitFeedback} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
                <input
                  type="text"
                  required
                  placeholder="Your Name"
                  value={guestName}
                  onChange={(e) => setGuestName(e.target.value)}
                  className="input-enterprise"
                />
                <input
                  type="text"
                  required
                  placeholder="Share feedback on screens, fields, or workflow..."
                  value={feedbackBody}
                  onChange={(e) => setFeedbackBody(e.target.value)}
                  className="input-enterprise sm:col-span-2"
                />
                <button
                  type="submit"
                  disabled={posting}
                  className="btn-primary px-4 py-2 rounded-xl text-xs font-semibold inline-flex items-center justify-center space-x-1.5"
                >
                  <Send className="h-3.5 w-3.5" />
                  <span>{posting ? 'Sending...' : 'Send Feedback'}</span>
                </button>
              </form>

              {comments.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-800">
                  {comments.map((c) => (
                    <div key={c.id} className="p-3 rounded-xl bg-[#0f172a] border border-slate-800 text-xs text-slate-200 flex items-center justify-between gap-3">
                      <span>{c.body}</span>
                      {c.created_at && (
                        <span className="text-[10px] font-mono text-slate-500 shrink-0">
                          {new Date(c.created_at).toLocaleDateString()}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </main>
    </div>
  );
}
