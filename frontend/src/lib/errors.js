// Turns an API error (uniform format) or a network error into a French message.
export function getErrorMessage(error) {
  if (!error) return "";
  if (!error.response) {
    return "Pas de connexion. Vérifiez votre réseau et réessayez.";
  }
  const apiError = error.response.data?.error;
  if (apiError?.message) return apiError.message;
  if (error.response.status === 401) return "Veuillez vous reconnecter.";
  if (error.response.status === 403) return "Vous n'avez pas le droit de faire cela.";
  if (error.response.status === 404) return "Élément introuvable.";
  if (error.response.status === 429) return "Trop de tentatives. Patientez un instant.";
  return "Une erreur est survenue. Réessayez plus tard.";
}

// Field errors from the API: { field: ["message"] } -> { field: "message" }
export function getFieldErrors(error) {
  const details = error?.response?.data?.error?.details;
  if (!details || typeof details !== "object") return {};
  return Object.fromEntries(
    Object.entries(details).map(([field, messages]) => [
      field,
      Array.isArray(messages) ? messages[0] : String(messages),
    ]),
  );
}
