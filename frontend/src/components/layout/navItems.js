// Navigation entries per role (see docs/design/wireframes.md, section 1).
// "Commandes" is added with S3-10; the cart with S3-09.
export function getNavItems(user) {
  if (!user) {
    return [
      { to: "/", label: "Accueil", end: true },
      { to: "/catalogue", label: "Produits" },
      { to: "/connexion", label: "Connexion" },
    ];
  }
  if (user.role === "admin") {
    // Four entries max (wireframes). The logo still leads home.
    return [
      { to: "/admin/vendeurs", label: "Vendeurs" },
      { to: "/admin/signalements", label: "Signalements" },
      { to: "/admin/journal", label: "Journal" },
      { to: "/profil", label: "Profil" },
    ];
  }
  if (user.role === "seller") {
    return [
      { to: "/", label: "Accueil", end: true },
      { to: "/vendeur/tableau-de-bord", label: "Tableau" },
      { to: "/vendeur/produits", label: "Produits" },
      { to: "/profil", label: "Profil" },
    ];
  }
  return [
    { to: "/", label: "Accueil", end: true },
    { to: "/catalogue", label: "Produits" },
    { to: "/profil", label: "Profil" },
  ];
}
