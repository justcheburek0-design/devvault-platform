// Core types for DevVault frontend

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_superuser: boolean;
  created_at: string;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  owner_id: string;
  plan: string;
  projects_limit: number;
  members_limit: number;
  vaultkeeper_enabled: boolean;
  created_at: string;
  updated_at: string;
  role?: string;
}

export interface OrganizationMember {
  id: string;
  user_id: string;
  organization_id: string;
  role: string;
  joined_at: string;
  email?: string;
  full_name?: string;
}

export interface Project {
  id: string;
  organization_id: string;
  name: string;
  slug: string;
  description: string | null;
  is_archived: boolean;
  created_at: string;
  updated_at: string;
  role?: string;
}

export interface ProjectMember {
  id: string;
  user_id: string;
  project_id: string;
  role: string;
  joined_at: string;
  email?: string;
  full_name?: string;
}

export interface Environment {
  id: string;
  project_id: string;
  name: string;
  slug: string;
  is_protected: boolean;
  created_at: string;
}

export interface SecretVersion {
  id: string;
  secret_id: string;
  version_number: number;
  created_by: string;
  change_summary: string | null;
  created_at: string;
}

export interface Secret {
  id: string;
  environment_id: string;
  key: string;
  value: string;
  description: string | null;
  is_masked: boolean;
  tags: string[];
  folder_id: string | null;
  version_number: number;
  rotation_days: number | null;
  expires_at: string | null;
  last_rotated_at: string | null;
  is_deleted: boolean;
  created_by: string;
  updated_by: string | null;
  created_at: string;
  updated_at: string;
  version_created_at?: string;
}

export interface AuditLog {
  id: string;
  user_id: string;
  organization_id: string | null;
  project_id: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details: Record<string, unknown>;
  ip_address: string | null;
  user_agent: string | null;
  timestamp: string;
}

export interface Webhook {
  id: string;
  project_id: string;
  url: string;
  events: string[];
  is_active: boolean;
  secret: string | null;
  last_triggered_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface APIKey {
  id: string;
  user_id: string;
  name: string;
  prefix: string;
  scopes: string[];
  environment_id: string | null;
  last_used_at: string | null;
  expires_at: string | null;
  is_active: boolean;
  created_at: string;
}

export interface SecretFolder {
  id: string;
  environment_id: string;
  name: string;
  parent_id: string | null;
  sort_order: number;
  created_at: string;
}

export interface PaginatedResponse<T> {
  total: number;
  page: number;
  page_size: number;
  items: T[];
  has_next: boolean;
  has_prev: boolean;
}

export interface DashboardStats {
  total_projects: number;
  total_environments: number;
  total_secrets: number;
  expiring_secrets: number;
  secrets_needing_rotation: number;
  recent_audit_logs: AuditLog[];
}

export type AppView =
  | 'dashboard'
  | 'secrets'
  | 'environments'
  | 'projects'
  | 'settings'
  | 'audit'
  | 'api-keys'
  | 'webhooks';
