const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

function getAuthHeader(): Record<string, string> {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("jatayu_token");
    if (token) {
      return { Authorization: `Bearer ${token}` };
    }
  }
  return {};
}

async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers = {
    "Content-Type": "application/json",
    ...getAuthHeader(),
    ...options.headers,
  };

  try {
    const res = await fetch(url, { ...options, headers });
    if (!res.ok) {
      if (res.status === 401 && typeof window !== "undefined" && !endpoint.startsWith("/auth/login") && !endpoint.startsWith("/auth/register")) {
        localStorage.removeItem("jatayu_token");
      }
      const data = await res.json().catch(() => ({ detail: res.statusText }));
      let message = res.statusText || `Request failed with status ${res.status}`;
      if (typeof data.detail === "string") {
        message = data.detail;
      } else if (Array.isArray(data.detail)) {
        message = data.detail.map((d: any) => d.msg || JSON.stringify(d)).join(", ");
      } else if (data.message && typeof data.message === "string") {
        message = data.message;
      }
      throw new Error(message);
    }
    return (await res.json()) as T;
  } catch (err: any) {
    console.error(`API Error on ${endpoint}:`, err);
    if (err instanceof TypeError || err?.message === "Failed to fetch") {
      throw new Error(
        "Unable to connect to the JATAYU backend API. Ensure the FastAPI server is running and BACKEND_INTERNAL_URL / NEXT_PUBLIC_API_URL is configured."
      );
    }
    throw err;
  }
}

export const api = {
  // Authentication
  register: (data: any) => request<any>("/auth/register", { method: "POST", body: JSON.stringify(data) }),
  login: (data: any) => request<any>("/auth/login", { method: "POST", body: JSON.stringify(data) }),
  getMe: () => request<any>("/auth/me"),
  updateProfile: (data: any) => request<any>("/auth/profile", { method: "PATCH", body: JSON.stringify(data) }),

  // Dashboard & Projects
  getDashboardStats: () => request<any>("/dashboard/stats"),
  listProjects: () => request<any[]>("/projects"),
  getProject: (id: string) => request<any>(`/projects/${id}`),
  createProject: (data: any) => request<any>("/projects", { method: "POST", body: JSON.stringify(data) }),
  updateProject: (id: string, data: any) => request<any>(`/projects/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteProject: (id: string) => request<any>(`/projects/${id}`, { method: "DELETE" }),

  // Pipeline Execution
  startResearch: (id: string) => request<any>(`/projects/${id}/start`, { method: "POST" }),
  pauseResearch: (id: string) => request<any>(`/projects/${id}/pause`, { method: "POST" }),
  resumeResearch: (id: string) => request<any>(`/projects/${id}/resume`, { method: "POST" }),
  cancelResearch: (id: string) => request<any>(`/projects/${id}/cancel`, { method: "POST" }),
  getProgress: (id: string) => request<any>(`/projects/${id}/progress`),

  // Papers
  listProjectPapers: (projectId: string, params: Record<string, any> = {}) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") query.append(k, String(v));
    });
    return request<any[]>(`/projects/${projectId}/papers?${query.toString()}`);
  },
  getPaper: (paperId: string) => request<any>(`/papers/${paperId}`),
  toggleBookmark: (paperId: string, projectId: string) =>
    request<any>(`/papers/${paperId}/bookmark?project_id=${projectId}`, { method: "POST" }),
  uploadPdf: async (projectId: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const token = typeof window !== "undefined" ? localStorage.getItem("jatayu_token") : null;
    const res = await fetch(`${API_BASE_URL}/projects/${projectId}/upload`, {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: formData,
    });
    if (!res.ok) throw new Error("PDF upload failed");
    return res.json();
  },

  // Research Gaps
  getProjectGaps: (projectId: string) => request<any[]>(`/projects/${projectId}/gaps`),

  // Opportunities & Blueprints
  listOpportunities: (projectId: string, level?: string) => {
    const query = level ? `?implementation_level=${level}` : "";
    return request<any[]>(`/projects/${projectId}/opportunities${query}`);
  },
  toggleSaveOpportunity: (oppId: string) => request<any>(`/opportunities/${oppId}/save`, { method: "POST" }),
  listBlueprints: (projectId: string) => request<any[]>(`/projects/${projectId}/blueprints`),

  // Reports
  listReports: (projectId: string) => request<any[]>(`/projects/${projectId}/reports`),
  getReport: (reportId: string) => request<any>(`/reports/${reportId}`),
  getExportUrl: (projectId: string, format: string) => `${API_BASE_URL}/projects/${projectId}/export/${format}`,

  // Chat
  getChatHistory: (projectId: string, scope = "project", paperId?: string) => {
    const query = new URLSearchParams({ chat_scope: scope });
    if (paperId) query.append("paper_id", paperId);
    return request<any[]>(`/projects/${projectId}/chat?${query.toString()}`);
  },
  sendChatMessage: (projectId: string, content: string, scope = "project", paperId?: string) =>
    request<any>(`/projects/${projectId}/chat`, {
      method: "POST",
      body: JSON.stringify({ content, chat_scope: scope, paper_id: paperId }),
    }),

  // Direct Academic Discovery
  discoverPapers: (q: string, source = "all", limit = 15) =>
    request<any>(`/discover?q=${encodeURIComponent(q)}&source=${source}&limit=${limit}`),

  // Settings & Integrations
  getSettingsStatus: () => request<any>("/settings/status"),
  updateApiKeys: (keys: { tinyfish_api_key?: string; gemini_api_key?: string; openai_api_key?: string }) =>
    request<any>("/settings/keys", { method: "POST", body: JSON.stringify(keys) }),
};

