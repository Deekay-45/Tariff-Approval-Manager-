export interface ApiResponseEnvelope<T> {
  data: T;
  message?: string;
}

export interface PaginatedEnvelope<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}
