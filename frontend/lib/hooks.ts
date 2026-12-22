import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAppStore } from "@/lib/store";

/**
 * Ensures an activeProject is resolved from the store or the backend project list,
 * preventing pages from hanging indefinitely when navigated to directly.
 */
export function useEnsureActiveProject() {
  const { activeProject, setActiveProject, setProjects } = useAppStore();
  const [resolvingProject, setResolvingProject] = useState(!activeProject);

  useEffect(() => {
    if (activeProject) {
      setResolvingProject(false);
      return;
    }
    let cancelled = false;
    api
      .listProjects()
      .then((list) => {
        if (cancelled) return;
        setProjects(list);
        if (list.length > 0) {
          setActiveProject(list[0]);
        }
      })
      .catch(() => {})
      .finally(() => {
        if (!cancelled) setResolvingProject(false);
      });

    return () => {
      cancelled = true;
    };
  }, [activeProject, setActiveProject, setProjects]);

  return { activeProject, resolvingProject };
}

