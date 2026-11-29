import { api } from "../../api/client";

export const catalogApi = {
  categories: () => api.get("/categories/").then((r) => r.data),
  products: (params) => api.get("/products/", { params }).then((r) => r.data),
  product: (id) => api.get(`/products/${id}/`).then((r) => r.data),
};
