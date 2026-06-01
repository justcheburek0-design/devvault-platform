import { create } from 'zustand';
import type { User, Organization, Project, Environment, AppView } from '../types';
import { api } from './client';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: {
    email: string;
    password: string;
    full_name: string;
  }) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  loading: false,

  login: async (email, password) => {
    const tokens = await api.login(email, password);
    localStorage.setItem('access_token', tokens.access_token);
    localStorage.setItem('refresh_token', tokens.refresh_token);
    const user = await api.getMe();
    localStorage.setItem('user', JSON.stringify(user));
    set({ user, isAuthenticated: true });
  },

  register: async (data) => {
    const user = await api.register(data);
    const tokens = await api.login(data.email, data.password);
    localStorage.setItem('access_token', tokens.access_token);
    localStorage.setItem('refresh_token', tokens.refresh_token);
    localStorage.setItem('user', JSON.stringify(user));
    set({ user, isAuthenticated: true });
  },

  logout: () => {
    api.logout();
    set({ user: null, isAuthenticated: false });
  },

  loadUser: async () => {
    set({ loading: true });
    try {
      const user = await api.getMe();
      set({ user, isAuthenticated: true, loading: false });
    } catch {
      try {
        const stored = localStorage.getItem('user');
        if (stored) set({ user: JSON.parse(stored), isAuthenticated: true });
      } catch {
        /* ignore */
      }
      set({ loading: false });
    }
  },
}));

interface OrgState {
  organizations: Organization[];
  currentOrg: Organization | null;
  loading: boolean;
  fetchOrgs: () => Promise<void>;
  setCurrentOrg: (org: Organization) => void;
}

export const useOrgStore = create<OrgState>((set) => ({
  organizations: [],
  currentOrg: null,
  loading: false,

  fetchOrgs: async () => {
    set({ loading: true });
    try {
      const res = await api.getProjects('', 1, 100);
      set({ organizations: res.items || [], loading: false });
    } catch {
      set({ loading: false });
    }
  },

  setCurrentOrg: (org) => set({ currentOrg: org }),
}));

interface ProjectState {
  projects: Project[];
  currentProject: Project | null;
  environments: Environment[];
  loading: boolean;
  fetchProjects: (orgId: string) => Promise<void>;
  setCurrentProject: (project: Project) => void;
  fetchEnvironments: (projectId: string) => Promise<void>;
}

export const useProjectStore = create<ProjectState>((set) => ({
  projects: [],
  currentProject: null,
  environments: [],
  loading: false,

  fetchProjects: async (orgId) => {
    set({ loading: true });
    try {
      const res = await api.getProjects(orgId);
      set({ projects: res.items || [], loading: false });
    } catch {
      set({ loading: false });
    }
  },

  setCurrentProject: (project) => set({ currentProject: project }),

  fetchEnvironments: async (projectId) => {
    try {
      const envs = await api.getEnvironments(projectId);
      set({ environments: envs });
    } catch {
      /* ignore */
    }
  },
}));

interface UIState {
  sidebarOpen: boolean;
  currentView: AppView;
  darkMode: boolean;
  toggleSidebar: () => void;
  setCurrentView: (view: AppView) => void;
  setSidebarOpen: (open: boolean) => void;
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  currentView: 'dashboard',
  darkMode: true,
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  setCurrentView: (view) => set({ currentView: view }),
  setSidebarOpen: (open) => set({ sidebarOpen: open }),
}));
