// Server-side API Service (not used in client components)
// This file is kept for potential server-side API route implementation

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://lyntx-api-1076381664461.asia-south1.run.app';

export interface Database {
  database_id: string;
  name: string;
  connection_string: string;
  host: string;
  port: number;
  region: string;
  tier: string;
  status: string;
  created_at: string;
  dashboard_url: string;
  features: {
    vectors: boolean;
    ai_queries: boolean;
    auto_backups: boolean;
  };
  // Additional fields for dashboard
  connections?: number;
  storage?: string;
  cpu?: string;
  queries?: string;
}

export interface CreateDatabaseRequest {
  name: string;
  region?: string;
  tier?: string;
}

export interface DatabaseMetrics {
  connections: number;
  queries_per_second: number;
  storage_used_gb: number;
  cpu_percent: number;
  memory_percent: number;
  cache_hit_ratio: number;
}

// Note: Server-side API implementation pending
// Use api-client.ts for all client-side API calls
export const api = {
  // All methods throw errors as server-side is not implemented
  createDatabase: async (): Promise<Database> => {
    throw new Error('Server-side API not implemented. Use api-client.ts');
  },
  listDatabases: async (): Promise<{ databases: Database[] }> => {
    throw new Error('Server-side API not implemented. Use api-client.ts');
  },
  getDatabase: async (): Promise<Database> => {
    throw new Error('Server-side API not implemented. Use api-client.ts');
  },
  deleteDatabase: async (): Promise<void> => {
    throw new Error('Server-side API not implemented. Use api-client.ts');
  },
  getDatabaseMetrics: async (): Promise<DatabaseMetrics> => {
    throw new Error('Server-side API not implemented. Use api-client.ts');
  },
};