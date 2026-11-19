const API_BASE = '/api/v1';

class ApiService {
  constructor() {
    this.token = localStorage.getItem('token') || null;
  }

  setToken(token) {
    this.token = token;
    if (token) {
      localStorage.setItem('token', token);
    } else {
      localStorage.removeItem('token');
    }
  }

  logout() {
    this.setToken(null);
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
        this.setToken(null);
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
    if (res.access_token) this.setToken(res.access_token);
    return res;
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
      if (data.access_token) this.setToken(data.access_token);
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
}

export const api = new ApiService();
