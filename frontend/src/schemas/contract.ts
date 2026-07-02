import { z } from "zod";

export const contractSchema = z.object({
  name: z.string().min(1, "Contract name is required.").max(255, "Contract name is too long."),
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

export type ContractFormValues = z.infer<typeof contractSchema>;
