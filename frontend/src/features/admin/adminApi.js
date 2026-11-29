import { api } from "../../api/client";

export const adminApi = {
  sellers: (params) => api.get("/admin/sellers/", { params }).then((r) => r.data),
  approveSeller: (id) => api.post(`/admin/sellers/${id}/approve/`).then((r) => r.data),
  rejectSeller: (id, reason) => api.post(`/admin/sellers/${id}/reject/`, { reason }).then((r) => r.data),
  suspendSeller: (id, reason) => api.post(`/admin/sellers/${id}/suspend/`, { reason }).then((r) => r.data),
  moderateProduct: (id, payload) => api.patch(`/admin/products/${id}/moderate/`, payload).then((r) => r.data),
  reports: (params) => api.get("/admin/reports/", { params }).then((r) => r.data),
  resolveReport: (id) => api.post(`/admin/reports/${id}/resolve/`).then((r) => r.data),
  createReport: (payload) => api.post("/reports/", payload).then((r) => r.data),
  auditLog: (params) => api.get("/admin/audit-log/", { params }).then((r) => r.data),
};
