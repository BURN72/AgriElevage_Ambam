import { useQuery } from "@tanstack/react-query";
import { PageHeader } from "../../components/ui/PageHeader";
import { EmptyState, ErrorState, Loading } from "../../components/ui/States";
import { getErrorMessage } from "../../lib/errors";
import { adminApi } from "./adminApi";
import { asList, formatDate } from "./sellerLabels";

export default function AuditLogPage() {
  const audit = useQuery({
    queryKey: ["admin-audit"],
    queryFn: () => adminApi.auditLog(),
  });
  const list = asList(audit.data);

  return (
    <section>
      <PageHeader title="Journal d'audit" />
      {audit.isPending && <Loading />}
      {audit.isError && <ErrorState message={getErrorMessage(audit.error)} onRetry={() => audit.refetch()} />}
      {audit.isSuccess && list.length === 0 && <EmptyState message="Aucune action enregistrée pour le moment." />}
      <ul className="flex flex-col gap-2">
        {list.map((entry) => (
          <li key={entry.id} className="rounded-card border border-line bg-surface p-3">
            <p className="text-sm text-ink-muted">{formatDate(entry.created_at)}</p>
            <p className="font-semibold">
              {entry.actor?.first_name ?? "Admin"} · {entry.action}
            </p>
            {entry.target && <p className="text-sm">{entry.target}</p>}
            {entry.details && <p className="text-sm text-ink-muted">{typeof entry.details === "string" ? entry.details : JSON.stringify(entry.details)}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}
