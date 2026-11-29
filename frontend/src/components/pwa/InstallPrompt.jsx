import { useEffect, useState } from "react";
import { Button } from "../ui/Button";

const DISMISS_KEY = "agri_pwa_install_dismissed";

export function InstallPrompt() {
  const [deferred, setDeferred] = useState(null);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (localStorage.getItem(DISMISS_KEY)) return undefined;
    function onPrompt(event) {
      event.preventDefault();
      setDeferred(event);
      setVisible(true);
    }
    window.addEventListener("beforeinstallprompt", onPrompt);
    return () => window.removeEventListener("beforeinstallprompt", onPrompt);
  }, []);

  if (!visible || !deferred) return null;

  return (
    <div role="region" aria-label="Installer l'application" className="border-b border-line bg-primary-50 px-3 py-3">
      <p className="mb-2 text-sm">Installer AgriElevage sur votre téléphone pour y accéder plus vite.</p>
      <div className="flex flex-wrap gap-2">
        <Button
          onClick={async () => {
            deferred.prompt();
            await deferred.userChoice;
            setVisible(false);
            setDeferred(null);
          }}
        >
          Installer
        </Button>
        <Button
          variant="secondary"
          onClick={() => {
            localStorage.setItem(DISMISS_KEY, "1");
            setVisible(false);
          }}
        >
          Plus tard
        </Button>
      </div>
    </div>
  );
}
