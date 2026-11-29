import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { catalogApi } from "./catalogApi";

export function useCategories() {
  return useQuery({
    queryKey: ["categories"],
    queryFn: catalogApi.categories,
    staleTime: 10 * 60_000,
    select: (data) => (Array.isArray(data) ? data : data.results ?? []),
  });
}

export function useProducts(params) {
  return useQuery({
    queryKey: ["products", params],
    queryFn: () => catalogApi.products(params),
    placeholderData: keepPreviousData,
  });
}

export function useProduct(id) {
  return useQuery({ queryKey: ["product", id], queryFn: () => catalogApi.product(id) });
}
