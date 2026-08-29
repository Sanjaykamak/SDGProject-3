import { useEffect } from "react";
import { useAsync } from "../hooks/useAsync";

export function useRefreshable<T>(loader: () => Promise<T>, extraDeps: unknown[] = []) {
  const state = useAsync(loader, extraDeps);
  useEffect(() => {
    const onRefresh = () => {
      void state.reload();
    };
    window.addEventListener("cropguard:refresh", onRefresh);
    return () => window.removeEventListener("cropguard:refresh", onRefresh);
  }, [state.reload]);
  return state;
}
