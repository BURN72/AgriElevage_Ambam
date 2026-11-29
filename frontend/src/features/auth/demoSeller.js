// Demo seller for Sprint 2 (simulated dashboard). Persona: Pascal Ondoua
// (docs/01-cahier-des-charges.md). Cleared on logout. Not a production account.

export const DEMO_REFRESH_TOKEN = "demo-seller-refresh";
export const DEMO_ACCESS_TOKEN = "demo-seller-access";

export const DEMO_SELLER_USER = {
  id: 9001,
  role: "seller",
  first_name: "Pascal",
  last_name: "Ondoua",
  phone: "670000001",
  email: "pascal.ondoua@demo.local",
  is_demo: true,
};

export const DEMO_SELLER_PROFILE = {
  id: 9001,
  user: DEMO_SELLER_USER.id,
  farm_name: "Ferme Ondoua",
  seller_type: "individual",
  location: "Ambam",
  description:
    "Planteur-éleveur près d'Ambam : cacao, plantain, manioc, volaille. Compte de démonstration pour le tableau de bord (Sprint 2).",
  status: "approved",
  rejection_reason: null,
};

const PROFILE_KEY = "agri_demo_seller_profile";

export function isDemoRefresh(refresh) {
  return refresh === DEMO_REFRESH_TOKEN;
}

export function readDemoSellerProfile() {
  try {
    const raw = sessionStorage.getItem(PROFILE_KEY);
    if (raw) return { ...DEMO_SELLER_PROFILE, ...JSON.parse(raw) };
  } catch {
    // Ignore broken storage and fall back to the default profile.
  }
  return { ...DEMO_SELLER_PROFILE };
}

export function writeDemoSellerProfile(patch) {
  const next = { ...readDemoSellerProfile(), ...patch, id: DEMO_SELLER_PROFILE.id, status: DEMO_SELLER_PROFILE.status };
  sessionStorage.setItem(PROFILE_KEY, JSON.stringify(next));
  return next;
}

export function clearDemoSellerProfile() {
  sessionStorage.removeItem(PROFILE_KEY);
}
