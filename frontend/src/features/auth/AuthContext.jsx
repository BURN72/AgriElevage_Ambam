import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { tokenStore } from "../../api/tokenStore";
import { authApi } from "./authApi";
import {
  clearDemoSellerProfile,
  DEMO_ACCESS_TOKEN,
  DEMO_REFRESH_TOKEN,
  DEMO_SELLER_USER,
  isDemoRefresh,
} from "./demoSeller";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(tokenStore.getRefresh()));

  // Restore the session after a page reload (real API or demo seller).
  useEffect(() => {
    const refresh = tokenStore.getRefresh();
    if (!refresh) return;
    if (isDemoRefresh(refresh)) {
      setUser(DEMO_SELLER_USER);
      setLoading(false);
      return;
    }
    authApi
      .me()
      .then(setUser)
      .catch(() => tokenStore.clear())
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    const onLogout = () => setUser(null);
    window.addEventListener("auth:logout", onLogout);
    return () => window.removeEventListener("auth:logout", onLogout);
  }, []);

  const login = useCallback(async (credentials) => {
    const tokens = await authApi.login(credentials);
    tokenStore.set(tokens.access, tokens.refresh);
    const profile = await authApi.me();
    setUser(profile);
    return profile;
  }, []);

  // Sprint 2: open the seller dashboard with simulated data, without the API.
  const loginAsDemoSeller = useCallback(() => {
    tokenStore.set(DEMO_ACCESS_TOKEN, DEMO_REFRESH_TOKEN);
    setUser(DEMO_SELLER_USER);
    return DEMO_SELLER_USER;
  }, []);

  const logout = useCallback(async () => {
    const refresh = tokenStore.getRefresh();
    if (isDemoRefresh(refresh)) {
      clearDemoSellerProfile();
      tokenStore.clear();
      setUser(null);
      return;
    }
    try {
      if (refresh) await authApi.logout(refresh);
    } catch {
      // Local logout must work even offline.
    }
    tokenStore.clear();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, login, loginAsDemoSeller, logout, updateUser: setUser }),
    [user, loading, login, loginAsDemoSeller, logout],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
