const API_BASE = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '');

class ApiService {
  constructor() {
    this.token = localStorage.getItem('token') || null;
    this.refreshToken = localStorage.getItem('refresh_token') || null;
    this._refreshPromise = null;
  }

  setToken(token, refreshToken = undefined) {
    this.token = token;
    if (token) {
      localStorage.setItem('token', token);
    } else {
      localStorage.removeItem('token');
    }
    if (refreshToken !== undefined) {
      this.refreshToken = refreshToken;
      if (refreshToken) {
        localStorage.setItem('refresh_token', refreshToken);
      } else {
        localStorage.removeItem('refresh_token');
      }
    }
  }

  async refreshAccessToken() {
    if (!this.refreshToken) return false;
    if (!this._refreshPromise) {
      this._refreshPromise = fetch(`${API_BASE}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: this.refreshToken }),
      })
        .then(async (res) => {
          if (!res.ok) return false;
          const data = await res.json();
          if (data.access_token) {
            this.setToken(data.access_token, data.refresh_token || null);
            return true;
          }
          return false;
        })
        .catch(() => false)
        .finally(() => {
          this._refreshPromise = null;
        });
    }
    return this._refreshPromise;
  }

  logout() {
    const activeToken = this.token;
    const activeRefresh = this.refreshToken;
    this.setToken(null, null);
    if (activeToken) {
      fetch(`${API_BASE}/auth/logout`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${activeToken}`,
        },
        body: JSON.stringify({ refresh_token: activeRefresh }),
      }).catch(() => {});
    }
  }

  getHeaders() {
    const headers = { 'Content-Type': 'application/json' };
    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }
    return headers;
  }

  async request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const headers = {
      ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...(this.token ? { 'Authorization': `Bearer ${this.token}` } : {}),
      ...options.headers,
    };

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (response.status === 401 && !endpoint.startsWith('/auth/')) {
        if (!options._retried && (await this.refreshAccessToken())) {
          return this.request(endpoint, { ...options, _retried: true });
        }
        this.setToken(null, null);
        throw new Error('Session expired or not authenticated. Please log in.');
      }

      if (!response.ok) {
        let errorMsg = '';
        const rawText = await response.text().catch(() => '');
        try {
          const errData = JSON.parse(rawText);
          if (typeof errData.detail === 'string') {
            errorMsg = errData.detail;
          } else if (Array.isArray(errData.detail)) {
            errorMsg = errData.detail.map(d => d.msg || JSON.stringify(d)).join('; ');
          } else if (errData.message) {
            errorMsg = errData.message;
          }
        } catch (_) {
          if (rawText.includes('ECONNREFUSED') || response.status === 502 || response.status === 503 || response.status === 504 || (response.status === 500 && rawText.includes('127.0.0.1:8000'))) {
            errorMsg = 'Backend server is offline (Port 8000). Please start the backend via run_app.bat.';
          } else {
            errorMsg = rawText && rawText.length < 200 ? rawText : `Server error (${response.status}): ${response.statusText || 'Internal Server Error'}`;
          }
        }
        throw new Error(errorMsg || `HTTP Error ${response.status}`);
      }

      if (response.headers.get('content-type')?.includes('application/json')) {
        return response.json();
      }
      return response.text();
    } catch (err) {
      if (err.message?.includes('Failed to fetch') || err.name === 'TypeError') {
        throw new Error('Cannot connect to backend server. Please verify backend is running on port 8000 (run_app.bat).');
      }
      throw err;
    }
  }

  // Auth
  async checkAdminExists() {
    return this.request('/auth/admin-exists');
  }

  async register(data) {
    const res = await this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (res.access_token) this.setToken(res.access_token, res.refresh_token || null);
    return res;
  }

  async forgotPassword(email) {
    return this.request('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    });
  }

  async resetPassword(token, newPassword) {
    return this.request('/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify({ token, new_password: newPassword }),
    });
  }

  async login(email, password) {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: formData,
      });

      if (!res.ok) {
        let errorMsg = 'Login failed';
        try {
          const err = await res.json();
          if (typeof err.detail === 'string') {
            errorMsg = err.detail;
          } else if (Array.isArray(err.detail)) {
            errorMsg = err.detail.map(d => d.msg || JSON.stringify(d)).join('; ');
          }
        } catch (_) {
          if (res.status === 502 || res.status === 503 || res.status === 504) {
            errorMsg = 'Backend server is not running (Port 8000). Please launch via run_app.bat.';
          } else {
            errorMsg = `Server error (${res.status}): ${res.statusText || 'Login failed'}`;
          }
        }
        throw new Error(errorMsg);
      }

      const data = await res.json();
      if (data.access_token) this.setToken(data.access_token, data.refresh_token || null);
      return data;
    } catch (err) {
      if (err.message?.includes('Failed to fetch') || err.name === 'TypeError') {
        throw new Error('Cannot connect to backend server. Please verify backend is running on port 8000 (run_app.bat).');
      }
      throw err;
    }
  }

  async getMe() {
    return this.request('/auth/me');
  }

  async updateProfile(data) {
    return this.request('/auth/me', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Admin User & System Management (SRS Section 3)
  async getUsers() {
    return this.request('/auth/users');
  }

  async updateUserRole(userId, newRole) {
    return this.request(`/auth/users/${userId}/role?new_role=${newRole}`, {
      method: 'PUT',
    });
  }

  async toggleUserStatus(userId) {
    return this.request(`/auth/users/${userId}/status`, {
      method: 'PUT',
    });
  }

  async getSystemStats() {
    return this.request('/auth/system/stats');
  }

  // Projects
  async getProjects(scope = 'mine') {
    return this.request(`/projects/?scope=${scope}`);
  }

  async createProject(data) {
    return this.request('/projects/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getProject(id) {
    return this.request(`/projects/${id}`);
  }

  async updateProject(id, data) {
    return this.request(`/projects/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async deleteProject(id) {
    return this.request(`/projects/${id}`, {
      method: 'DELETE',
    });
  }

  async getProjectMembers(projectId) {
    return this.request(`/projects/${projectId}/members`);
  }

  async addProjectMember(projectId, email, role = 'developer') {
    return this.request(`/projects/${projectId}/members`, {
      method: 'POST',
      body: JSON.stringify({ email, role }),
    });
  }

  async removeProjectMember(projectId, userId) {
    return this.request(`/projects/${projectId}/members/${userId}`, {
      method: 'DELETE',
    });
  }

  // Requirements
  async getRequirements(projectId) {
    return this.request(`/requirements/${projectId}`);
  }

  async saveRequirements(projectId, data) {
    return this.request(`/requirements/${projectId}`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async uploadDocument(projectId, file) {
    const formData = new FormData();
    formData.append('file', file);
    return this.request(`/requirements/${projectId}/upload-document`, {
      method: 'POST',
      body: formData,
    });
  }

  // AI Generators
  async analyzeRequirements(projectId) {
    return this.request(`/projects/${projectId}/ai/analyze`, { method: 'POST' });
  }

  async submitClarifications(projectId, answers) {
    return this.request(`/projects/${projectId}/ai/clarify`, {
      method: 'POST',
      body: JSON.stringify({ answers }),
    });
  }

  async generateModules(projectId) {
    return this.request(`/projects/${projectId}/ai/modules`, { method: 'POST' });
  }

  async getModules(projectId) {
    return this.request(`/projects/${projectId}/modules`);
  }

  async generateUserStories(projectId) {
    return this.request(`/projects/${projectId}/ai/stories`, { method: 'POST' });
  }

  async getUserStories(projectId) {
    return this.request(`/projects/${projectId}/stories`);
  }

  async updateUserStory(projectId, storyId, data) {
    return this.request(`/projects/${projectId}/stories/${storyId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async generateDatabase(projectId) {
    return this.request(`/projects/${projectId}/ai/database`, { method: 'POST' });
  }

  async getDatabase(projectId) {
    return this.request(`/projects/${projectId}/database`);
  }

  async generatePrototype(projectId) {
    return this.request(`/projects/${projectId}/ai/prototype`, { method: 'POST' });
  }

  async getPrototype(projectId) {
    return this.request(`/projects/${projectId}/prototype`);
  }

  async modifyPrototype(projectId, instruction) {
    return this.request(`/projects/${projectId}/ai/prototype/modify`, {
      method: 'POST',
      body: JSON.stringify({ instruction }),
    });
  }

  async getVersions(projectId) {
    return this.request(`/projects/${projectId}/versions`);
  }

  async getAIHistory(projectId) {
    return this.request(`/projects/${projectId}/ai/history`);
  }

  // Exports
  getExportUrl(projectId, type) {
    return `${API_BASE}/projects/${projectId}/export/${type}`;
  }

  async downloadExport(projectId, type) {
    const url = this.getExportUrl(projectId, type);
    const response = await fetch(url, {
      headers: {
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
      },
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: 'Export failed' }));
      throw new Error(err.detail || `Export failed (${response.status})`);
    }

    const blob = await response.blob();
    const fileName = response.headers.get('content-disposition')?.match(/filename="?([^";]+)"?/)?.[1] || `${type}.download`;
    const objectUrl = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = objectUrl;
    anchor.download = fileName;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
  }

  async compareVersion(projectId, versionNumber) {
    return this.request(`/projects/${projectId}/versions/${versionNumber}/compare`);
  }

  async restoreVersion(projectId, versionNumber) {
    return this.request(`/projects/${projectId}/versions/${versionNumber}/restore`, {
      method: 'POST',
    });
  }

  async enablePrototypeShare(projectId) {
    return this.request(`/projects/${projectId}/prototype/share`, {
      method: 'POST',
    });
  }

  async disablePrototypeShare(projectId) {
    return this.request(`/projects/${projectId}/prototype/share`, {
      method: 'DELETE',
    });
  }

  async getSharedPrototype(shareToken) {
    return this.request(`/public/prototypes/${shareToken}`);
  }

  async getSharedPrototypeComments(shareToken) {
    return this.request(`/public/prototypes/${shareToken}/comments`);
  }

  async addSharedPrototypeComment(shareToken, guestName, body) {
    return this.request(`/public/prototypes/${shareToken}/comments`, {
      method: 'POST',
      body: JSON.stringify({ guest_name: guestName, body }),
    });
  }

  async updatePrototypeScreens(projectId, screens, summary = 'Visual screen customization') {
    return this.request(`/projects/${projectId}/prototype/screens`, {
      method: 'PUT',
      body: JSON.stringify({ screens, summary }),
    });
  }

  async runFullPipelineStream(projectId, onEvent) {
    const response = await fetch(`${API_BASE}/projects/${projectId}/ai/pipeline/stream`, {
      method: 'POST',
      headers: {
        ...(this.token ? { Authorization: `Bearer ${this.token}` } : {}),
      },
    });
    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: 'Streaming pipeline failed' }));
      throw new Error(err.detail || `Pipeline error (${response.status})`);
    }
    if (!response.body) {
      throw new Error('Streaming response body unavailable');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split('\n\n');
      buffer = frames.pop() || '';
      for (const frame of frames) {
        const line = frame.split('\n').find((l) => l.startsWith('data: '));
        if (line) {
          const parsed = JSON.parse(line.slice(6));
          if (onEvent) onEvent(parsed);
          if (parsed.status === 'error') {
            throw new Error(parsed.message || 'Pipeline failed');
          }
        }
      }
    }
  }

  async getProjectComments(projectId) {
    return this.request(`/projects/${projectId}/comments`);
  }

  async addProjectComment(projectId, section, body) {
    return this.request(`/projects/${projectId}/comments`, {
      method: 'POST',
      body: JSON.stringify({ section, body }),
    });
  }

  async toggleCommentResolved(projectId, commentId) {
    return this.request(`/projects/${projectId}/comments/${commentId}/resolve`, {
      method: 'PATCH',
    });
  }

  async approveProjectSpec(projectId, note = '') {
    return this.request(`/projects/${projectId}/approve`, {
      method: 'POST',
      body: JSON.stringify({ note }),
    });
  }

  async getAuditLogs(params = {}) {
    const query = new URLSearchParams();
    if (params.action) query.set('action', params.action);
    if (params.resource_type) query.set('resource_type', params.resource_type);
    const qs = query.toString() ? `?${query.toString()}` : '';
    return this.request(`/auth/audit-logs${qs}`);
  }

  async getProjectActivity(projectId) {
    return this.request(`/projects/${projectId}/activity`);
  }

  async getProjectJobs(projectId) {
    return this.request(`/projects/${projectId}/jobs`);
  }

  async listOrganizations() {
    return this.request('/orgs/');
  }

  async createOrganization(data) {
    return this.request('/orgs/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async prepareGitHubPush(projectId, payload) {
    return this.request(`/projects/${projectId}/integrations/github-push`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  async syncStoriesToJira(projectId, payload) {
    return this.request(`/projects/${projectId}/integrations/jira-sync`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  async getSystemConfig() {
    return this.request('/system/config');
  }

  async getProjectTraceability(projectId) {
    return this.request(`/projects/${projectId}/traceability`);
  }
}

export const api = new ApiService();
