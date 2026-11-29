import { api } from "../../api/client";

export const authApi = {
  register: (payload) => api.post("/auth/register/", payload).then((r) => r.data),
  login: (payload) => api.post("/auth/login/", payload).then((r) => r.data),
  logout: (refresh) => api.post("/auth/logout/", { refresh }),
  me: () => api.get("/users/me/").then((r) => r.data),
};
