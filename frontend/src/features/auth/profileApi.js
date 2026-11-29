import { api } from "../../api/client";

// Routes from docs/03-architecture.md (section 6, "Profils").
export const profileApi = {
  updateMe: (payload) => api.patch("/users/me/", payload).then((r) => r.data),
  sellerMe: () => api.get("/sellers/me/").then((r) => r.data),
  updateSellerMe: (payload) => api.patch("/sellers/me/", payload).then((r) => r.data),
  publicSeller: (id) => api.get(`/sellers/${id}/`).then((r) => r.data),
};
