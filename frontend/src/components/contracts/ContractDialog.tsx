import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { contractSchema, ContractFormValues } from "@/schemas/contract";
import { Contract } from "@/types";
import { X } from "lucide-react";

interface ContractDialogProps {
  contract: Contract | null;
  open: boolean;
  onClose: () => void;
  onCreate: (payload: { name: string; valid_from: string; valid_until: string }) => Promise<any>;
  onUpdate: (data: { id: string; payload: Partial<ContractFormValues> }) => Promise<any>;
}

export function ContractDialog({ contract, open, onClose, onCreate, onUpdate }: ContractDialogProps) {
  if (!open) return null;

  const isEdit = !!contract;

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ContractFormValues>({
    resolver: zodResolver(contractSchema),
    defaultValues: {
      name: contract?.name ?? "",
      valid_from: contract?.valid_from ?? "",
      valid_until: contract?.valid_until ?? "",
    },
  });

  const onSubmit = async (values: ContractFormValues) => {
    try {
      if (isEdit && contract) {
        await onUpdate({ id: contract.id, payload: values });
      } else {
        await onCreate(values);
      }
      onClose();
    } catch (e) {
      // Errors are caught and handled by react-query custom hook mutations
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-slate-900 border rounded-lg shadow-lg w-full max-w-lg overflow-hidden">
        <div className="flex items-center justify-between p-6 border-b">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">
            {isEdit ? "Edit Contract" : "New Contract"}
          </h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Contract Name
            </label>
            <input
              type="text"
              {...register("name")}
              placeholder="e.g. EU-US-LOGISTICS-2025"
              className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white ${
                errors.name ? "border-destructive focus:ring-destructive/20" : ""
              }`}
            />
            {errors.name && (
              <span className="text-xs text-destructive mt-1 block">{errors.name.message}</span>
            )}
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Valid From
              </label>
              <input
                type="date"
                {...register("valid_from")}
                className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white ${
                  errors.valid_from ? "border-destructive" : ""
                }`}
              />
              {errors.valid_from && (
                <span className="text-xs text-destructive mt-1 block">
                  {errors.valid_from.message}
                </span>
              )}
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Valid Until
              </label>
              <input
                type="date"
                {...register("valid_until")}
                className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white ${
                  errors.valid_until ? "border-destructive" : ""
                }`}
              />
              {errors.valid_until && (
                <span className="text-xs text-destructive mt-1 block">
                  {errors.valid_until.message}
                </span>
              )}
            </div>
          </div>

          <div className="flex justify-end gap-3 border-t pt-6 mt-6">
            <button
              type="button"
              onClick={onClose}
              disabled={isSubmitting}
              className="px-4 py-2 border rounded-md text-sm font-semibold hover:bg-slate-50 dark:hover:bg-slate-800 dark:text-slate-300"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-4 py-2 bg-primary text-primary-foreground rounded-md text-sm font-semibold hover:opacity-90 disabled:opacity-50"
            >
              {isSubmitting ? "Saving..." : isEdit ? "Save Changes" : "Create Contract"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
