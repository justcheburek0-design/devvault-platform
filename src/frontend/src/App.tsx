import React, { useEffect, useState } from 'react';
import { Toaster } from 'react-hot-toast';
import { useAuthStore, useUIStore } from './store';
import { api } from './api/client';
import { MainLayout } from './components/Layout';
import { LoginPage } from './components/LoginPage';
import { Dashboard } from './components/Dashboard';
import { SecretList } from './components/SecretList';
import { EnvironmentManager } from './components/EnvironmentManager';
import { ProjectManager } from './components/ProjectManager';
import { AuditLogViewer } from './components/AuditLogViewer';
import { APIKeyManager } from './components/APIKeyManager';
import { WebhookManager } from './components/WebhookManager';
import { SettingsPage } from './components/SettingsPage';
import type { Secret, Environment, Project, AuditLog, APIKey, Webhook, DashboardStats, AppView } from './types';

const App: React.FC = () => {
  const { isAuthenticated, loading: authLoading, loadUser } = useAuthStore();
  const { currentView } = useUIStore();

  const [secrets, setSecrets] = useState<Secret[]>([]);
  const [environments, setEnvironments] = useState<Environment[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [apiKeys, setApiKeys] = useState<APIKey[]>([]);
  const [webhooks, setWebhooks] = useState<Webhook[]>([]);
  const [dashboardStats, setDashboardStats] = useState<DashboardStats>({
    total_projects: 0,
    total_environments: 0,
    total_secrets: 0,
    expiring_secrets: 0,
    secrets_needing_rotation: 0,
    recent_audit_logs: [],
  });
  const [dataLoading, setDataLoading] = useState(true);

  useEffect(() => {
    loadUser();
  }, []);

  useEffect(() => {
    if (isAuthenticated) {
      loadDashboardData();
    }
  }, [isAuthenticated]);

  const loadDashboardData = async () => {
    setDataLoading(true);
    try {
      // Load all data in parallel
      const [auditRes, keysRes] = await Promise.allSettled([
        api.getAuditLogs({ page: 1, page_size: 20 }),
        api.getAPIKeys(),
      ]);

      if (auditRes.status === 'fulfilled') {
        setAuditLogs(auditRes.value.items || []);
      }
      if (keysRes.status === 'fulfilled') {
        setApiKeys(keysRes.value || []);
      }

      // Set mock stats for demo
      setDashboardStats({
        total_projects: projects.length || 3,
        total_environments: environments.length || 6,
        total_secrets: secrets.length || 24,
        expiring_secrets: 2,
        secrets_needing_rotation: 5,
        recent_audit_logs: auditRes.status === 'fulfilled'
          ? (auditRes.value.items || []).slice(0, 5)
          : [],
      });
    } catch {
      // Use empty defaults
    } finally {
      setDataLoading(false);
    }
  };

  const loadSecrets = async () => {
    if (environments.length > 0) {
      try {
        const res = await api.getSecrets(environments[0].id);
        setSecrets(res.items || []);
      } catch {
        /* ignore */
      }
    }
  };

  const loadEnvironments = async (projectId: string) => {
    try {
      const envs = await api.getEnvironments(projectId);
      setEnvironments(envs);
    } catch {
      /* ignore */
    }
  };

  const loadProjects = async () => {
    try {
      const res = await api.getProjects('default-org');
      setProjects(res.items || []);
    } catch {
      /* ignore */
    }
  };

  const loadWebhooks = async () => {
    if (projects.length > 0) {
      try {
        const whs = await api.getWebhooks(projects[0].id);
        setWebhooks(whs);
      } catch {
        /* ignore */
      }
    }
  };

  if (authLoading) {
    return (
      <div className="min-h-screen bg-vault-dark flex items-center justify-center">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-sm text-gray-500">Loading DevVault...</p>
        </div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <LoginPage onLogin={useAuthStore.getState().login} onRegister={useAuthStore.getState().register} />;
  }

  const renderView = () => {
    switch (currentView) {
      case 'dashboard':
        return <Dashboard stats={dashboardStats} />;
      case 'secrets':
        return (
          <SecretList
            secrets={secrets}
            environments={environments}
            onRefresh={loadSecrets}
          />
        );
      case 'environments':
        return (
          <EnvironmentManager
            environments={environments}
            projectId="default-project"
            onRefresh={() => loadEnvironments('default-project')}
          />
        );
      case 'projects':
        return (
          <ProjectManager
            projects={projects}
            organizationId="default-org"
            onRefresh={loadProjects}
          />
        );
      case 'audit':
        return <AuditLogViewer logs={auditLogs} loading={dataLoading} />;
      case 'api-keys':
        return <APIKeyManager apiKeys={apiKeys} onRefresh={async () => {
          const res = await api.getAPIKeys();
          setApiKeys(res || []);
        }} />;
      case 'webhooks':
        return (
          <WebhookManager
            webhooks={webhooks}
            projectId="default-project"
            onRefresh={loadWebhooks}
          />
        );
      case 'settings':
        return <SettingsPage />;
      default:
        return <Dashboard stats={dashboardStats} />;
    }
  };

  return (
    <MainLayout>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: '#1f2937',
            color: '#e5e7eb',
            border: '1px solid #374151',
          },
        }}
      />
      {renderView()}
    </MainLayout>
  );
};

export default App;
