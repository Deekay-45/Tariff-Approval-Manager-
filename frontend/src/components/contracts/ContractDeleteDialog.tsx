import { Contract } from "@/types";
import { AlertTriangle, X } from "lucide-react";
import { useState } from "react";

interface ContractDeleteDialogProps {
  contract: Contract;
  open: boolean;
  onClose: () => void;
  onConfirm: () => Promise<void>;
}

export function ContractDeleteDialog({ contract, open, onClose, onConfirm }: ContractDeleteDialogProps) {
  const [isDeleting, setIsDeleting] = useState(false);

  if (!open) return null;

  const handleDelete = async () => {
    setIsDeleting(true);
    try {
      await onConfirm();
    } catch (e) {
      // Handled in react-query hook mutator (toast notification triggers)
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-slate-900 border rounded-lg shadow-lg w-full max-w-md overflow-hidden">
        <div className="flex items-center justify-between p-6 border-b">
          <div className="flex items-center gap-2 text-destructive">
            <AlertTriangle className="h-5 w-5" />
            <h3 className="text-lg font-bold">Delete Contract</h3>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="p-6 space-y-4">
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Are you sure you want to delete the contract{" "}
            <strong className="text-slate-900 dark:text-white">"{contract.name}"</strong>?
          </p>
          <div className="bg-destructive/10 text-destructive text-xs p-3 rounded border border-destructive/20 leading-relaxed">
            <strong>Warning:</strong> This will permanently delete the contract and all associated draft, pending, or rejected tariffs. This action is destructive and cannot be undone. Active/approved tariffs will block deletion.
          </div>
        </div>

        <div className="flex justify-end gap-3 p-6 border-t bg-slate-50 dark:bg-slate-800/50">
          <button
            type="button"
            onClick={onClose}
            disabled={isDeleting}
            className="px-4 py-2 border rounded-md text-sm font-semibold hover:bg-slate-50 dark:hover:bg-slate-800 dark:text-slate-300"
          >
            Cancel
          </button>
          <button
            onClick={handleDelete}
            disabled={isDeleting}
            className="px-4 py-2 bg-destructive text-destructive-foreground rounded-md text-sm font-semibold hover:bg-destructive/90 disabled:opacity-50"
          >
            {isDeleting ? "Deleting..." : "Confirm Delete"}
          </button>
        </div>
      </div>
    </div>
  );
}
