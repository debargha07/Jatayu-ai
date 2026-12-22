import { create } from "zustand";

interface UserProfile {
  institution?: string;
  academic_level?: string;
  primary_domain?: string;
  research_interests?: string[];
  onboarding_completed?: boolean;
}

interface User {
  id: string;
  email: string;
  full_name: string;
  profile?: UserProfile;
}

interface Project {
  id: string;
  title: string;
  domain: string;
  topic: string;
  status: string;
  progress_percentage: number;
  current_stage: string;
}

interface AppState {
  user: User | null;
  token: string | null;
  projects: Project[];
  activeProject: Project | null;
  sidebarCollapsed: boolean;
  setUser: (user: User | null) => void;
  setToken: (token: string | null) => void;
  setProjects: (projects: Project[]) => void;
  setActiveProject: (project: Project | null) => void;
  toggleSidebar: () => void;
  logout: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  user: null,
  token: typeof window !== "undefined" ? localStorage.getItem("jatayu_token") : null,
  projects: [],
  activeProject: null,
  sidebarCollapsed: false,
  setUser: (user) => set({ user }),
  setToken: (token) => {
    if (typeof window !== "undefined") {
      if (token) localStorage.setItem("jatayu_token", token);
      else localStorage.removeItem("jatayu_token");
    }
    set({ token, projects: [], activeProject: null });
  },
  setProjects: (projects) => set({ projects }),
  setActiveProject: (project) => set({ activeProject: project }),
  toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
  logout: () => {
    if (typeof window !== "undefined") {
      localStorage.removeItem("jatayu_token");
    }
    set({ user: null, token: null, projects: [], activeProject: null });
  },
}));

