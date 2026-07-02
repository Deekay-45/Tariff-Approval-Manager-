import { z } from "zod";

export const tariffSchema = z.object({
  contract_id: z.string().min(1, "Parent contract is required."),
  container_size: z.enum(["20FT", "40FT", "45FT"], {
    errorMap: () => ({ message: "Please select a container size." }),
  }),
  move_type: z.enum(["IMPORT", "EXPORT", "TRANSSHIPMENT"], {
    errorMap: () => ({ message: "Please select a move type." }),
  }),
  currency: z.enum(["USD", "EUR"], {
    errorMap: () => ({ message: "Please select a currency." }),
  }),
  price: z.string()
    .min(1, "Price is required.")
    .refine((val) => {
      const num = parseFloat(val);
      return !isNaN(num) && num > 0;
    }, { message: "Price must be a positive number." }),
  valid_from: z.string().min(1, "Start date is required."),
  valid_until: z.string().min(1, "End date is required."),
}).refine((data) => {
  const start = new Date(data.valid_from);
  const end = new Date(data.valid_until);
  return start < end;
}, {
  message: "Start date must be strictly before end date",
  path: ["valid_until"],
});

export type TariffFormValues = z.infer<typeof tariffSchema>;
