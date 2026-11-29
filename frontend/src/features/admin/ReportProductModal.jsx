import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Button } from "../../components/ui/Button";
import { Field } from "../../components/ui/Field";
import { Modal } from "../../components/ui/Modal";
import { getErrorMessage } from "../../lib/errors";
import { adminApi } from "./adminApi";
import { REPORT_REASONS } from "./sellerLabels";

export function ReportProductModal({ open, productId, onClose }) {
  const [reason, setReason] = useState("misleading_price");
  const [details, setDetails] = useState("");
  const [done, setDone] = useState(false);

  const mutation = useMutation({
    mutationFn: () =>
      adminApi.createReport({
        product: productId,
        reason,
        details: details.trim(),
      }),
    onSuccess: () => setDone(true),
  });

  function close() {
    setDone(false);
    setDetails("");
    setReason("misleading_price");
    onClose();
  }

  return (
    <Modal open={open} title="Signaler ce produit" onClose={close}>
      {done ? (
        <div className="flex flex-col gap-3">
          <p role="status">Merci. Votre signalement a été envoyé.</p>
          <Button onClick={close}>Fermer</Button>
        </div>
      ) : (
        <form
          className="flex flex-col gap-3"
          onSubmit={(event) => {
            event.preventDefault();
            mutation.mutate();
          }}
        >
          <fieldset className="flex flex-col gap-2">
            <legend className="mb-1 font-medium">Motif</legend>
            {REPORT_REASONS.map((item) => (
              <label key={item.value} className="inline-flex min-h-11 items-center gap-2">
                <input
                  type="radio"
                  name="reason"
                  value={item.value}
                  checked={reason === item.value}
                  onChange={() => setReason(item.value)}
                />
                {item.label}
              </label>
            ))}
          </fieldset>
          <Field
            label="Précisions (facultatif)"
            as="textarea"
            rows={3}
            value={details}
            onChange={(e) => setDetails(e.target.value)}
          />
          {mutation.isError && (
            <p role="alert" className="rounded-control bg-danger-50 p-3 text-danger">
              {getErrorMessage(mutation.error)}
            </p>
          )}
          <Button type="submit" loading={mutation.isPending}>
            Envoyer le signalement
          </Button>
        </form>
      )}
    </Modal>
  );
}
