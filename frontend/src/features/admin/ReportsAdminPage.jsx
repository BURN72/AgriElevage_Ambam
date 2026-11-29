import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "../../components/ui/Badge";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { PageHeader } from "../../components/ui/PageHeader";
import { EmptyState, ErrorState, Loading } from "../../components/ui/States";
import { getErrorMessage } from "../../lib/errors";
import { adminApi } from "./adminApi";
import { REPORT_REASONS, REPORT_STATUS, asList, formatDate } from "./sellerLabels";

function reasonLabel(value) {
  return REPORT_REASONS.find((r) => r.value === value)?.label ?? value;
}

export default function ReportsAdminPage() {
  const [status, setStatus] = useState("open");
  const [feedback, setFeedback] = useState("");
  const queryClient = useQueryClient();

  const reports = useQuery({
    queryKey: ["admin-reports", status],
    queryFn: () => adminApi.reports({ status: status || undefined }),
  });

  const resolve = useMutation({
    mutationFn: (id) => adminApi.resolveReport(id),
    onSuccess: () => {
      setFeedback("Signalement clos.");
      queryClient.invalidateQueries({ queryKey: ["admin-reports"] });
      queryClient.invalidateQueries({ queryKey: ["admin-audit"] });
    },
  });

  const hideProduct = useMutation({
    mutationFn: (productId) => adminApi.moderateProduct(productId, { hidden: true }),
    onSuccess: () => {
      setFeedback("Produit masqué.");
      queryClient.invalidateQueries({ queryKey: ["admin-reports"] });
      queryClient.invalidateQueries({ queryKey: ["admin-audit"] });
    },
  });

  const list = asList(reports.data);

  return (
    <section>
      <PageHeader title="Signalements" />
      <div className="mb-4">
        <Field label="Statut" as="select" value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">Tous</option>
          <option value="open">Ouverts</option>
          <option value="resolved">Clos</option>
        </Field>
      </div>
      {feedback && (
        <p role="status" className="mb-3 rounded-control bg-primary-50 p-3 text-primary-dark">
          {feedback}
        </p>
      )}
      {reports.isPending && <Loading />}
      {reports.isError && <ErrorState message={getErrorMessage(reports.error)} onRetry={() => reports.refetch()} />}
      {reports.isSuccess && list.length === 0 && <EmptyState message="Aucun signalement pour ce filtre." />}
      <ul className="flex flex-col gap-3">
        {list.map((report) => {
          const statusMeta = REPORT_STATUS[report.status] ?? REPORT_STATUS.open;
          const productId = report.product?.id ?? report.product;
          return (
            <li key={report.id} className="rounded-card bg-surface p-3 shadow-card">
              <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                <h2 className="font-semibold">
                  {productId ? (
                    <>
                      Produit :{" "}
                      <Link to={`/produits/${productId}`} className="text-primary underline">
                        {report.product?.name ?? `#${productId}`}
                      </Link>
                    </>
                  ) : (
                    <>Vendeur : {report.seller?.farm_name ?? report.seller}</>
                  )}
                </h2>
                <Badge tone={statusMeta.tone}>{statusMeta.label}</Badge>
              </div>
              <p>Motif : {reasonLabel(report.reason)}</p>
              {report.details && <p className="text-sm text-ink-muted">{report.details}</p>}
              <p className="mt-1 text-sm text-ink-muted">
                Par : {report.author?.first_name ?? "Utilisateur"} · {formatDate(report.created_at)}
              </p>
              {report.status === "open" && (
                <div className="mt-3 flex flex-wrap gap-2">
                  {productId && (
                    <Button
                      variant="danger"
                      loading={hideProduct.isPending}
                      onClick={() =>
                        hideProduct.mutate(productId, {
                          onError: (err) => setFeedback(getErrorMessage(err)),
                        })
                      }
                    >
                      Masquer le produit
                    </Button>
                  )}
                  <Button
                    variant="secondary"
                    loading={resolve.isPending}
                    onClick={() =>
                      resolve.mutate(report.id, {
                        onError: (err) => setFeedback(getErrorMessage(err)),
                      })
                    }
                  >
                    Clore le signalement
                  </Button>
                </div>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
