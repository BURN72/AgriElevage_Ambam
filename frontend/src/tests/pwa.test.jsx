import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { OfflineBanner } from "../components/pwa/OfflineBanner";
import { InstallPrompt } from "../components/pwa/InstallPrompt";

describe("OfflineBanner", () => {
  it("shows a French offline message when the browser goes offline", () => {
    Object.defineProperty(navigator, "onLine", { configurable: true, value: true });
    render(<OfflineBanner />);
    expect(screen.queryByText(/hors connexion/i)).toBeNull();
    Object.defineProperty(navigator, "onLine", { configurable: true, value: false });
    fireEvent(window, new Event("offline"));
    expect(screen.getByText(/hors connexion/i)).toBeTruthy();
  });
});

describe("InstallPrompt", () => {
  it("shows install and later actions when beforeinstallprompt fires", () => {
    localStorage.removeItem("agri_pwa_install_dismissed");
    render(<InstallPrompt />);
    const event = new Event("beforeinstallprompt");
    event.preventDefault = () => {};
    Object.defineProperty(event, "prompt", { value: () => Promise.resolve() });
    fireEvent(window, event);
    expect(screen.getByText(/Installer AgriElevage/i)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Installer" })).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Plus tard" }));
    expect(localStorage.getItem("agri_pwa_install_dismissed")).toBe("1");
  });
});
