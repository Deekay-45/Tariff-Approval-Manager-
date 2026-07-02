import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { tariffSchema, TariffFormValues } from "@/schemas/tariff";
import { Tariff, Contract } from "@/types";
import { useQuery } from "@tanstack/react-query";
import { axiosInstance } from "@/lib/axios";
import { X } from "lucide-react";

interface TariffDialogProps {
  tariff: Tariff | null;
  open: boolean;
  onClose: () => void;
  onCreate: (payload: any) => Promise<any>;
  onUpdate: (data: { id: string; payload: any }) => Promise<any>;
}

export function TariffDialog({ tariff, open, onClose, onCreate, onUpdate }: TariffDialogProps) {
  const isEdit = !!tariff;

  // Retrieve contracts list to populate select field options
  const { data: contractsData } = useQuery({
    queryKey: ["contracts-all-list"],
    queryFn: async () => {
      const { data } = await axiosInstance.get("/contracts", {
        params: { page: 1, page_size: 100 },
      });
      return data.items as Contract[];
    },
    enabled: open,
  });

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<TariffFormValues>({
    resolver: zodResolver(tariffSchema),
    defaultValues: {
      contract_id: tariff?.contract_id ?? "",
      container_size: tariff?.container_size ?? "20FT",
      move_type: tariff?.move_type ?? "IMPORT",
      currency: tariff?.currency ?? "USD",
      price: tariff?.price ?? "",
      valid_from: tariff?.valid_from ?? "",
      valid_until: tariff?.valid_until ?? "",
    },
  });

  const selectedSize = watch("container_size");
  const selectedMoveType = watch("move_type");
  const selectedCurrency = watch("currency");
  const selectedContractId = watch("contract_id");

  const onSubmit = async (values: TariffFormValues) => {
    try {
      if (isEdit && tariff) {
        // contract_id is immutable on update, so filter it out
        const { contract_id, ...updatePayload } = values;
        await onUpdate({ id: tariff.id, payload: updatePayload });
      } else {
        await onCreate(values);
      }
      onClose();
    } catch (e) {
      // Handled via custom React Query hooks
    }
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-slate-900 border rounded-lg shadow-lg w-full max-w-lg overflow-hidden">
        <div className="flex items-center justify-between p-6 border-b">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">
            {isEdit ? "Edit Tariff" : "New Tariff"}
          </h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Parent Contract
            </label>
            <select
              {...register("contract_id")}
              disabled={isEdit}
              value={selectedContractId}
              onChange={(e) => setValue("contract_id", e.target.value, { shouldValidate: true })}
              className="w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white disabled:opacity-50"
            >
              <option value="">Select Contract</option>
              {contractsData?.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} ({c.valid_from} to {c.valid_until})
                </option>
              ))}
            </select>
            {errors.contract_id && (
              <span className="text-xs text-destructive mt-1 block">
                {errors.contract_id.message}
              </span>
            )}
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Size
              </label>
              <select
                value={selectedSize}
                onChange={(e) =>
                  setValue("container_size", e.target.value as any, { shouldValidate: true })
                }
                className="w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white"
              >
                <option value="20FT">20FT</option>
                <option value="40FT">40FT</option>
                <option value="45FT">45FT</option>
              </select>
              {errors.container_size && (
                <span className="text-xs text-destructive mt-1 block">
                  {errors.container_size.message}
                </span>
              )}
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Move Type
              </label>
              <select
                value={selectedMoveType}
                onChange={(e) =>
                  setValue("move_type", e.target.value as any, { shouldValidate: true })
                }
                className="w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white"
              >
                <option value="IMPORT">IMPORT</option>
                <option value="EXPORT">EXPORT</option>
                <option value="TRANSSHIPMENT">TRANSSHIPMENT</option>
              </select>
              {errors.move_type && (
                <span className="text-xs text-destructive mt-1 block font-medium">
                  {errors.move_type.message}
                </span>
              )}
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
                Currency
              </label>
              <select
                value={selectedCurrency}
                onChange={(e) =>
                  setValue("currency", e.target.value as any, { shouldValidate: true })
                }
                className="w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white"
              >
                <option value="USD">USD</option>
                <option value="EUR">EUR</option>
              </select>
              {errors.currency && (
                <span className="text-xs text-destructive mt-1 block font-medium">
                  {errors.currency.message}
                </span>
              )}
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-700 dark:text-slate-300 mb-2">
              Price
            </label>
            <input
              type="text"
              {...register("price")}
              placeholder="0.00"
              className={`w-full px-4 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-slate-800 dark:border-slate-700 dark:text-white ${
                errors.price ? "border-destructive focus:ring-destructive/20" : ""
              }`}
            />
            {errors.price && (
              <span className="text-xs text-destructive mt-1 block font-medium">
                {errors.price.message}
              </span>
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
              {isSubmitting ? "Saving..." : isEdit ? "Save Changes" : "Create Tariff"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
