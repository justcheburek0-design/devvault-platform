import axios, { AxiosInstance, AxiosError } from 'axios';
import type { TokenPair, User, PaginatedResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

class ApiClient {
  private client: AxiosInstance;
  private refreshPromise: Promise<string> | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: { 'Content-Type': 'application/json' },
    });

    this.client.interceptors.request.use((config) => {
      const token = localStorage.getItem('access_token');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest = error.config;
        if (error.response?.status === 401 && originalRequest) {
          try {
            const newToken = await this.refreshToken();
            originalRequest.headers.Authorization = `Bearer ${newToken}`;
            return this.client(originalRequest);
          } catch {
            this.logout();
            window.location.href = '/login';
          }
        }
        return Promise.reject(error);
      }
    );
  }

  private async refreshToken(): Promise<string> {
    if (this.refreshPromise) return this.refreshPromise;
    this.refreshPromise = (async () => {
      const refreshToken = localStorage.getItem('refresh_token');
      const res = await axios.post(`${API_BASE_URL}/auth/refresh`, {
        refresh_token: refreshToken,
      });
      const tokens: TokenPair = res.data;
      localStorage.setItem('access_token', tokens.access_token);
      localStorage.setItem('refresh_token', tokens.refresh_token);
      return tokens.access_token;
    })();
    try {
      return await this.refreshPromise;
    } finally {
      this.refreshPromise = null;
    }
  }

  // Auth
  async login(email: string, password: string): Promise<TokenPair> {
    const res = await this.client.post('/auth/login', { email, password });
    return res.data;
  }

  async register(data: {
    email: string;
    password: string;
    full_name: string;
  }): Promise<User> {
    const res = await this.client.post('/auth/register', data);
    return res.data;
  }

  async changePassword(
    currentPassword: string,
    newPassword: string
  ): Promise<void> {
    await this.client.post('/auth/change-password', {
      current_password: currentPassword,
      new_password: newPassword,
    });
  }

  async getMe(): Promise<User> {
    const res = await this.client.get('/auth/me');
    return res.data;
  }

  // Projects
  async getProjects(
    orgId: string,
    page = 1,
    pageSize = 50,
    search?: string,
    archived?: boolean
  ): Promise<PaginatedResponse<any>> {
    const res = await this.client.get(`/organizations/${orgId}/projects`, {
      params: { page, page_size: pageSize, search, archived },
    });
    return res.data;
  }

  async createProject(orgId: string, data: any): Promise<any> {
    const res = await this.client.post(`/organizations/${orgId}/projects`, data);
    return res.data;
  }

  async getProject(projectId: string): Promise<any> {
    const res = await this.client.get(`/projects/${projectId}`);
    return res.data;
  }

  async updateProject(projectId: string, data: any): Promise<any> {
    const res = await this.client.put(`/projects/${projectId}`, data);
    return res.data;
  }

  async deleteProject(projectId: string): Promise<void> {
    await this.client.delete(`/projects/${projectId}`);
  }

  // Environments
  async getEnvironments(projectId: string): Promise<any[]> {
    const res = await this.client.get(`/projects/${projectId}/environments`);
    return res.data;
  }

  async createEnvironment(projectId: string, data: any): Promise<any> {
    const res = await this.client.post(
      `/projects/${projectId}/environments`,
      data
    );
    return res.data;
  }

  async updateEnvironment(envId: string, data: any): Promise<any> {
    const res = await this.client.put(`/environments/${envId}`, data);
    return res.data;
  }

  async deleteEnvironment(envId: string): Promise<void> {
    await this.client.delete(`/environments/${envId}`);
  }

  // Secrets
  async getSecrets(
    envId: string,
    page = 1,
    pageSize = 50,
    search?: string,
    tags?: string
  ): Promise<PaginatedResponse<any>> {
    const res = await this.client.get('/secrets', {
      params: {
        environment_id: envId,
        page,
        page_size: pageSize,
        search,
        tags,
      },
    });
    return res.data;
  }

  async getSecret(secretId: string): Promise<any> {
    const res = await this.client.get(`/secrets/${secretId}`);
    return res.data;
  }

  async getSecretValue(secretId: string): Promise<string> {
    const res = await this.client.get(`/secrets/${secretId}`, {
      params: { reveal: true },
    });
    return res.data.value;
  }

  async createSecret(data: any): Promise<any> {
    const res = await this.client.post('/secrets', data);
    return res.data;
  }

  async updateSecret(secretId: string, data: any): Promise<any> {
    const res = await this.client.put(`/secrets/${secretId}`, data);
    return res.data;
  }

  async deleteSecret(secretId: string): Promise<void> {
    await this.client.delete(`/secrets/${secretId}`);
  }

  async bulkImportSecrets(envId: string, secrets: any[]): Promise<any> {
    const res = await this.client.post('/secrets/bulk-import', {
      environment_id: envId,
      secrets,
    });
    return res.data;
  }

  async getSecretVersions(secretId: string): Promise<any[]> {
    const res = await this.client.get(`/secrets/${secretId}/versions`);
    return res.data.items || [];
  }

  async exportSecrets(
    envId: string,
    format: string
  ): Promise<string> {
    const res = await this.client.get(`/secrets/export/${envId}`, {
      params: { format },
      responseType: 'text',
    });
    return res.data;
  }

  async getExpiringSecrets(days = 14): Promise<any[]> {
    const res = await this.client.get('/secrets/notifications/expiring', {
      params: { days },
    });
    return res.data.items || [];
  }

  async rotateSecret(secretId: string): Promise<any> {
    const res = await this.client.post(`/secrets/${secretId}/rotate`);
    return res.data;
  }

  // Audit
  async getAuditLogs(params: Record<string, any> = {}): Promise<PaginatedResponse<any>> {
    const res = await this.client.get('/audit', { params });
    return res.data;
  }

  // API Keys
  async getAPIKeys(): Promise<any[]> {
    const res = await this.client.get('/api-keys');
    return res.data.items || [];
  }

  async createAPIKey(data: any): Promise<any> {
    const res = await this.client.post('/api-keys', data);
    return res.data;
  }

  async revokeAPIKey(keyId: string): Promise<void> {
    await this.client.delete(`/api-keys/${keyId}`);
  }

  // Webhooks
  async getWebhooks(projectId: string): Promise<any[]> {
    const res = await this.client.get(`/webhooks/project/${projectId}`);
    return res.data.items || [];
  }

  async createWebhook(data: any): Promise<any> {
    const res = await this.client.post('/webhooks', data);
    return res.data;
  }

  async updateWebhook(webhookId: string, data: any): Promise<any> {
    const res = await this.client.put(`/webhooks/${webhookId}`, data);
    return res.data;
  }

  async deleteWebhook(webhookId: string): Promise<void> {
    await this.client.delete(`/webhooks/${webhookId}`);
  }

  // Folders
  async getFolders(envId: string): Promise<any[]> {
    const res = await this.client.get(`/folders/environment/${envId}`);
    return res.data.items || [];
  }

  async createFolder(data: any): Promise<any> {
    const res = await this.client.post('/folders', data);
    return res.data;
  }

  // Health
  async healthCheck(): Promise<any> {
    const res = await this.client.get('/health');
    return res.data;
  }

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
  }
}

export const api = new ApiClient();
export default api;
