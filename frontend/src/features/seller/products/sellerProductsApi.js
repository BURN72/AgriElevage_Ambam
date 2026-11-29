import { api } from "../../../api/client";

export const sellerProductsApi = {
  mine: (params) => api.get("/sellers/me/products/", { params }).then((r) => r.data),
  create: (payload) => api.post("/products/", payload).then((r) => r.data),
  update: (id, payload) => api.patch(`/products/${id}/`, payload).then((r) => r.data),
  uploadImage: (id, file) => {
    const body = new FormData();
    body.append("image", file);
    return api.post(`/products/${id}/images/`, body).then((r) => r.data);
  },
};
