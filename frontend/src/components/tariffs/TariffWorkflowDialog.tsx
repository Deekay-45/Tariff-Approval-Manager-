import { Tariff } from "@/types";
import { X, AlertCircle } from "lucide-react";
import { useState } from "react";
import { formatCurrency } from "@/lib/utils";

interface TariffWorkflowDialogProps {
  tariff: Tariff;
  action: "APPROVE" | "REJECT";
  open: boolean;
  onClose: () => void;
  onConfirmApprove: (id: string) => Promise<any>;
  onConfirmReject: (id: string, reason: string) => Promise<any>;
}

export function TariffWorkflowDialog({
  tariff,
  action,
  open,
  onClose,
  onConfirmApprove,
  onConfirmReject,
}: TariffWorkflowDialogProps) {
  const [reason, setReason] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!open) return null;

  const isReject = action === "REJECT";

  const handleConfirm = async () => {
    if (isReject && (!reason.trim() || reason.length < 10)) {
      setError("Please provide a rejection reason (minimum 10 characters).");
      return;
    }

    setIsSubmitting(true);
    setError("");

    try {
      if (isReject) {
        await onConfirmReject(tariff.id, reason);
      } else {
        await onConfirmApprove(tariff.id);
      }
      onClose();
    } catch (err: any) {
      const detail = err.response?.data?.detail || "Action failed.";
      setError(detail);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-slate-900 border rounded-lg shadow-lg w-full max-w-md overflow-hidden">
        <div className="flex items-center justify-between p-6 border-b">
          <h3
            className={`text-lg font-bold ${
              isReject ? "text-red-600" : "text-slate-900 dark:text-white"
            }`}
          >
            {isReject ? "Reject Tariff" : "Approve Tariff"}
          </h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="p-6 space-y-4">
          <div className="bg-slate-50 dark:bg-slate-800 p-4 rounded-md space-y-2 border text-sm text-slate-600 dark:text-slate-400">
            <div>
              <strong>Contract:</strong> {tariff.contract_name || tariff.contract_id}
            </div>
            <div>
              <strong>Move:</strong> {tariff.container_size} {tariff.move_type}
            </div>
            <div>
              <strong>Price:</strong> {formatCurrency(tariff.price, tariff.currency)}
            </div>
            <div>
              <strong>Validity:</strong> {tariff.valid_from} to {tariff.valid_until}
            </div>
          </div>

          {!isReject ? (
            <p className="text-sm text-slate-600 dark:text-slate-400 leading-relaxed">
              Confirming this approval will make this tariff active. Overlap check will be run on the database.
            </p>
          ) : (
            <div className="space-y-2">
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300">
                Rejection Reason
              </label>
              <textarea
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                placeholder="Describe the reason for rejection (min 10 characters)..."
                rows={4}
                className="w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white text-sm"
              />
            </div>
          )}

          {error && (
            <div className="flex items-start gap-2 bg-destructive/10 text-destructive text-xs p-3 rounded border border-destructive/20">
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}
        </div>

        <div className="flex justify-end gap-3 p-6 border-t bg-slate-50 dark:bg-slate-800/50">
          <button
            type="button"
            onClick={onClose}
            disabled={isSubmitting}
            className="px-4 py-2 border rounded-md text-sm font-semibold hover:bg-slate-50 dark:hover:bg-slate-800 dark:text-slate-300"
          >
            Cancel
          </button>
          <button
            onClick={handleConfirm}
            disabled={isSubmitting}
            className={`px-4 py-2 text-white rounded-md text-sm font-semibold hover:opacity-90 disabled:opacity-50 ${
              isReject ? "bg-red-600 hover:bg-red-700" : "bg-primary"
            }`}
          >
            {isSubmitting ? "Processing..." : isReject ? "Confirm Rejection" : "Confirm Approval"}
          </button>
        </div>
      </div>
    </div>
  );
}
