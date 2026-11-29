import { useQuery } from "@tanstack/react-query";
import { dashboardApi } from "./dashboardApi";

export function useDashboard(period) {
  return useQuery({
    queryKey: ["seller-dashboard", period],
    queryFn: () => dashboardApi.get(period),
  });
}
