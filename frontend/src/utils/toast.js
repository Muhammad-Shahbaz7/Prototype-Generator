const listeners = new Set();

export function notify(message, type = 'info') {
  const id = `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`;
  const toast = { id, message: String(message || ''), type };
  listeners.forEach((fn) => fn(toast));
}

export function subscribeToasts(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}
