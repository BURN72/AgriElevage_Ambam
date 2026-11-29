import { api } from "../../api/client";
import { tokenStore } from "../../api/tokenStore";
import {
  DEMO_SELLER_USER,
  isDemoRefresh,
  readDemoSellerProfile,
  writeDemoSellerProfile,
} from "./demoSeller";

function isDemoSession() {
  return isDemoRefresh(tokenStore.getRefresh());
}

// Routes from docs/03-architecture.md (section 6, "Profils").
// Demo seller (Sprint 2) is served locally so the profile pages work without the API.
export const profileApi = {
  updateMe: (payload) => {
    if (isDemoSession()) {
      return Promise.resolve({ ...DEMO_SELLER_USER, ...payload, id: DEMO_SELLER_USER.id, role: "seller", is_demo: true });
    }
    return api.patch("/users/me/", payload).then((r) => r.data);
  },
  sellerMe: () => {
    if (isDemoSession()) return Promise.resolve(readDemoSellerProfile());
    return api.get("/sellers/me/").then((r) => r.data);
  },
  updateSellerMe: (payload) => {
    if (isDemoSession()) return Promise.resolve(writeDemoSellerProfile(payload));
    return api.patch("/sellers/me/", payload).then((r) => r.data);
  },
  publicSeller: (id) => {
    if (isDemoSession() && String(id) === String(DEMO_SELLER_USER.id)) {
      return Promise.resolve(readDemoSellerProfile());
    }
    return api.get(`/sellers/${id}/`).then((r) => r.data);
  },
};
