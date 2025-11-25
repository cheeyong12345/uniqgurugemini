import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ChatMessage {
  message: string;
  session_id?: string;
  language?: string;
}

export interface ChatResponse {
  response: string;
  confidence: number;
  escalate: boolean;
  session_id: string;
  language: string;
  sources: string[];
}

export interface HealthCheckResponse {
  status: string;
  vector_store: string;
  llm_provider: string;
  llm_model: string;
  embedding_model: string;
  version: string;
}

export const chatAPI = {
  sendMessage: async (data: ChatMessage): Promise<ChatResponse> => {
    const response = await apiClient.post('/chat/', data);
    return response.data;
  },

  healthCheck: async (): Promise<HealthCheckResponse> => {
    const response = await apiClient.get('/health/');
    return response.data;
  },

  getHistory: async (sessionId: string) => {
    const response = await apiClient.get(`/chat/history/${sessionId}/`);
    return response.data;
  },
};

export default apiClient;
