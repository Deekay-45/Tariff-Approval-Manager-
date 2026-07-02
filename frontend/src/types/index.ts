export type UserRole = "CREATOR" | "APPROVER" | "VIEWER";
export type ContainerSize = "20FT" | "40FT" | "45FT";
export type MoveType = "IMPORT" | "EXPORT" | "TRANSSHIPMENT";
export type Currency = "USD" | "EUR";
export type TariffStatus = "DRAFT" | "PENDING" | "APPROVED" | "REJECTED";

export interface User {
  id: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Contract {
  id: string;
  name: string;
  valid_from: string;
  valid_until: string;
  created_at: string;
  updated_at: string;
  tariffs_count?: number;
}

export interface Tariff {
  id: string;
  contract_id: string;
  container_size: ContainerSize;
  move_type: MoveType;
  currency: Currency;
  price: string; // Decimals are returned as strings in JSON
  valid_from: string;
  valid_until: string;
  status: TariffStatus;
  rejected_reason: string | null;
  created_by: string;
  approved_by: string | null;
  creator_email: string | null;
  approver_email: string | null;
  contract_name: string | null;
  created_at: string;
  updated_at: string;
}

export interface AuthState {
  token: string | null;
  user: {
    id: string;
    email: string;
    role: UserRole;
  } | null;
  isAuthenticated: boolean;
}

// Re-export PaginatedEnvelope from api.ts to make it importable from @/types
export type { PaginatedEnvelope } from "./api";
