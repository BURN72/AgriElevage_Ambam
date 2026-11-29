import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { PageHeader } from "../../components/ui/PageHeader";
import { EmptyState, ErrorState, Loading } from "../../components/ui/States";
import { getErrorMessage } from "../../lib/errors";
import { adminApi } from "./adminApi";
import { ReasonModal } from "./ReasonModal";
import { FARM_TYPES, SELLER_STATUS, asList } from "./sellerLabels";

export default function SellersAdminPage() {
  const [status, setStatus] = useState("pending");
  const [action, setAction] = useState(null);
  const [feedback, setFeedback] = useState("");
  const queryClient = useQueryClient();

  const sellers = useQuery({
    queryKey: ["admin-sellers", status],
    queryFn: () => adminApi.sellers({ status: status || undefined }),
  });

  const mutation = useMutation({
    mutationFn: async ({ type, id, reason }) => {
      if (type === "approve") return adminApi.approveSeller(id);
      if (type === "reject") return adminApi.rejectSeller(id, reason);
      return adminApi.suspendSeller(id, reason);
    },
    onSuccess: (_data, variables) => {
      const messages = {
        approve: "Vendeur validé.",
        reject: "Vendeur rejeté.",
        suspend: "Vendeur suspendu.",
      };
      setFeedback(messages[variables.type]);
      queryClient.invalidateQueries({ queryKey: ["admin-sellers"] });
      queryClient.invalidateQueries({ queryKey: ["admin-audit"] });
    },
  });

  const list = asList(sellers.data);

  return (
    <section>
      <PageHeader title="Vendeurs" />
      <div className="mb-4">
        <Field label="Statut" as="select" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">Tous</option>
          <option value="pending">En attente</option>
          <option value="approved">Validés</option>
          <option value="rejected">Rejetés</option>
          <option value="suspended">Suspendus</option>
        </Field>
      </div>
      {feedback && (
        <p role="status" className="mb-3 rounded-control bg-primary-50 p-3 text-primary-dark">
          {feedback}
        </p>
      )}
      {sellers.isPending && <Loading />}
      {sellers.isError && <ErrorState message={getErrorMessage(sellers.error)} onRetry={() => sellers.refetch()} />}
      {sellers.isSuccess && list.length === 0 && <EmptyState message="Aucun vendeur pour ce filtre." />}
      <ul className="flex flex-col gap-3">
        {list.map((seller) => {
          const statusMeta = SELLER_STATUS[seller.status] ?? SELLER_STATUS.pending;
          return (
            <li key={seller.id} className="rounded-card bg-surface p-3 shadow-card">
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-semibold">{seller.farm_name}</h2>
                <Badge tone={statusMeta.tone}>{statusMeta.label}</Badge>
              </div>
              <p className="text-sm text-ink-muted">
                {FARM_TYPES[seller.farm_type] ?? seller.farm_type}
                {seller.location ? ` · ${seller.location}` : ""}
              </p>
              <div className="mt-3 flex flex-wrap gap-2">
                {seller.status === "pending" && (
                  <>
                    <Button
                      loading={mutation.isPending && action?.id === seller.id && action?.type === "approve"}
                      onClick={() => {
                        setAction({ type: "approve", id: seller.id });
                        mutation.mutate(
                          { type: "approve", id: seller.id },
                          { onError: (err) => setFeedback(getErrorMessage(err)), onSettled: () => setAction(null) },
                        );
                      }}
                    >
                      Valider
                    </Button>
                    <Button variant="danger" onClick={() => setAction({ type: "reject", id: seller.id })}>
                      Rejeter
                    </Button>
                  </>
                )}
                {seller.status === "approved" && (
                  <Button variant="danger" onClick={() => setAction({ type: "suspend", id: seller.id })}>
                    Suspendre
                  </Button>
                )}
              </div>
            </li>
          );
        })}
      </ul>
      <ReasonModal
        open={action?.type === "reject" || action?.type === "suspend"}
        title={action?.type === "reject" ? "Rejeter le vendeur" : "Suspendre le vendeur"}
        confirmLabel={action?.type === "reject" ? "Rejeter" : "Suspendre"}
        onClose={() => setAction(null)}
        onConfirm={async (reason) => {
          try {
            await mutation.mutateAsync({ type: action.type, id: action.id, reason });
          } catch (err) {
            throw new Error(getErrorMessage(err));
          }
        }}
      />
    </section>
  );
}
