import { getMockDashboard } from "./mockDashboardData";

const USE_MOCK = true;

function delay(ms = 200) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

// Same response shape as the future endpoints in docs/03-architecture.md.
// S3-12 will set USE_MOCK to false and call the real API.
export const dashboardApi = {
  async get(period) {
    if (USE_MOCK) {
      await delay();
      return getMockDashboard(period);
    }
    throw new Error("Real dashboard API is not wired yet (S3-12).");
  },
};
