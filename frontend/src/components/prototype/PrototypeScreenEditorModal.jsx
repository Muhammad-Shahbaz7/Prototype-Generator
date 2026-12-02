import React, { useState, useEffect } from 'react';
import { X, Sliders, Plus, Trash2, ArrowUp, ArrowDown } from 'lucide-react';
import { notify } from '../../utils/toast';

export default function PrototypeScreenEditorModal({
  isOpen,
  onClose,
  screens = [],
  activeScreenIndex = 0,
  onSaveScreens,
}) {
  const [draftScreens, setDraftScreens] = useState([]);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (isOpen) {
      setDraftScreens(JSON.parse(JSON.stringify(screens || [])));
    }
  }, [isOpen, screens]);

  if (!isOpen || !draftScreens[activeScreenIndex]) return null;

  const active = draftScreens[activeScreenIndex];

  const updateActive = (patch) => {
    setDraftScreens((prev) =>
      prev.map((s, idx) => (idx === activeScreenIndex ? { ...s, ...patch } : s))
    );
  };

  const updateStat = (statIdx, field, val) => {
    const nextStats = (active.stats || []).map((st, i) =>
      i === statIdx ? { ...st, [field]: val } : st
    );
    updateActive({ stats: nextStats });
  };

  const addColumn = () => {
    const nextCols = [...(active.columns || []), 'Notes'];
    updateActive({ columns: nextCols });
  };

  const removeColumn = (colIdx) => {
    if ((active.columns || []).length <= 2) return;
    updateActive({ columns: active.columns.filter((_, i) => i !== colIdx) });
  };

  const moveScreen = (dir) => {
    const target = activeScreenIndex + dir;
    if (target < 0 || target >= draftScreens.length) return;
    const copy = [...draftScreens];
    const [item] = copy.splice(activeScreenIndex, 1);
    copy.splice(target, 0, item);
    setDraftScreens(copy);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!onSaveScreens) return;
    setSaving(true);
    try {
      await onSaveScreens(draftScreens, `Edited '${active.title}' visually`);
      notify('Visual screen changes saved as a new version', 'success');
      onClose();
    } catch (err) {
      notify(err.message || 'Failed to save visual edits', 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="relative w-full max-w-xl max-h-[85vh] flex flex-col rounded-2xl bg-[#1e293b] border border-slate-700/80 shadow-modal overflow-hidden text-slate-100">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-700/80 bg-[#0f172a]">
          <div className="flex items-center space-x-2.5">
            <div className="h-8 w-8 rounded-lg bg-indigo-950 border border-indigo-800 flex items-center justify-center text-indigo-400">
              <Sliders className="h-4 w-4" />
            </div>
            <div>
              <h3 className="text-sm font-semibold text-white">Visual Screen Editor</h3>
              <p className="text-xs text-slate-400">Customize layout metadata without writing prompts</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSave} className="p-6 space-y-4 overflow-y-auto flex-1">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
            <div className="sm:col-span-2">
              <label className="block text-xs font-semibold text-slate-300 mb-1">Screen Title</label>
              <input
                type="text"
                required
                value={active.title || ''}
                onChange={(e) => updateActive({ title: e.target.value })}
                className="input-enterprise"
              />
            </div>
            <div className="flex items-center space-x-1.5">
              <button
                type="button"
                disabled={activeScreenIndex === 0}
                onClick={() => moveScreen(-1)}
                title="Move screen earlier"
                className="flex-1 py-2 rounded-lg border border-slate-700 bg-slate-900 text-xs flex items-center justify-center hover:bg-slate-800 disabled:opacity-40"
              >
                <ArrowUp className="h-3.5 w-3.5" />
              </button>
              <button
                type="button"
                disabled={activeScreenIndex >= draftScreens.length - 1}
                onClick={() => moveScreen(1)}
                title="Move screen later"
                className="flex-1 py-2 rounded-lg border border-slate-700 bg-slate-900 text-xs flex items-center justify-center hover:bg-slate-800 disabled:opacity-40"
              >
                <ArrowDown className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1">Screen Description</label>
            <textarea
              rows={2}
              value={active.description || ''}
              onChange={(e) => updateActive({ description: e.target.value })}
              className="input-enterprise resize-none"
            />
          </div>

          {Array.isArray(active.stats) && active.stats.length > 0 && (
            <div className="space-y-2">
              <label className="block text-xs font-semibold text-slate-300">KPI Tiles</label>
              <div className="space-y-2">
                {active.stats.map((st, idx) => (
                  <div key={idx} className="grid grid-cols-3 gap-2">
                    <input
                      type="text"
                      value={st.label || ''}
                      onChange={(e) => updateStat(idx, 'label', e.target.value)}
                      placeholder="Label"
                      className="input-enterprise col-span-2"
                    />
                    <input
                      type="text"
                      value={st.value || ''}
                      onChange={(e) => updateStat(idx, 'value', e.target.value)}
                      placeholder="Value"
                      className="input-enterprise"
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {Array.isArray(active.columns) && active.columns.length > 0 && (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-xs font-semibold text-slate-300">Table Columns</label>
                <button
                  type="button"
                  onClick={addColumn}
                  className="text-xs text-indigo-400 hover:text-indigo-300 inline-flex items-center space-x-1 font-semibold"
                >
                  <Plus className="h-3.5 w-3.5" />
                  <span>Add Column</span>
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {active.columns.map((col, idx) => (
                  <div key={idx} className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-[#0f172a] border border-slate-700 text-xs">
                    <input
                      type="text"
                      value={col}
                      onChange={(e) => {
                        const next = [...active.columns];
                        next[idx] = e.target.value;
                        updateActive({ columns: next });
                      }}
                      className="bg-transparent text-slate-200 w-24 focus:outline-none"
                    />
                    <button
                      type="button"
                      onClick={() => removeColumn(idx)}
                      className="text-slate-500 hover:text-rose-400"
                    >
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="pt-3 flex justify-end space-x-2 border-t border-slate-700/70">
            <button type="button" onClick={onClose} className="btn-secondary px-3.5 py-2 rounded-lg text-xs">
              Cancel
            </button>
            <button type="submit" disabled={saving} className="btn-primary px-4 py-2 rounded-lg text-xs font-semibold">
              {saving ? 'Saving Version...' : 'Save Visual Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
