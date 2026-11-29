// Access token lives in memory only. The refresh token is kept in sessionStorage
// so the session survives a page reload (cleared when the tab is closed).
const REFRESH_KEY = "agri_refresh";
let accessToken = null;

export const tokenStore = {
  getAccess: () => accessToken,
  getRefresh: () => sessionStorage.getItem(REFRESH_KEY),
  set(access, refresh) {
    accessToken = access;
    if (refresh) sessionStorage.setItem(REFRESH_KEY, refresh);
  },
  clear() {
    accessToken = null;
    sessionStorage.removeItem(REFRESH_KEY);
  },
};
