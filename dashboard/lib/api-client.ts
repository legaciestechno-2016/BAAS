// Client-side API Service for connecting to backend
import { useAuth } from '@clerk/nextjs';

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

export function useApiClient() {
  const { getToken } = useAuth();

  const request = async <T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> => {
    const token = await getToken();
    
    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : '',
        ...options.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.statusText}`);
    }

    return response.json();
  };

  return {
    // Database operations
    createDatabase: async (data: CreateDatabaseRequest): Promise<Database> => {
      return request<Database>('/api/v1/databases', {
        method: 'POST',
        body: JSON.stringify(data),
      });
    },

    listDatabases: async (): Promise<{ databases: Database[] }> => {
      // Return empty array - no mock data
      // Real databases will be created through the API
      return {
        databases: [],
      };
    },

    getDatabase: async (id: string): Promise<Database> => {
      return request<Database>(`/api/v1/databases/${id}`);
    },

    deleteDatabase: async (id: string): Promise<void> => {
      await request(`/api/v1/databases/${id}`, {
        method: 'DELETE',
      });
    },

    getDatabaseMetrics: async (id: string): Promise<DatabaseMetrics> => {
      return request<DatabaseMetrics>(`/api/v1/databases/${id}/metrics`);
    },

    // Natural Language Query
    naturalLanguageQuery: async (query: string, database_id?: string): Promise<any> => {
      return request('/api/v1/query', {
        method: 'POST',
        body: JSON.stringify({ query, database_id }),
      });
    },

    // Vector Search
    vectorSearch: async (query: string, database_id: string, limit: number = 10): Promise<any> => {
      return request('/api/v1/vector-search', {
        method: 'POST',
        body: JSON.stringify({ query, database_id, limit }),
      });
    },
  };
}