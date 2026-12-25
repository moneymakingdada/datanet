export type NetworkCode = "mtn" | "telecel" | "airteltigo";

export interface Bundle {
  id: number;
  network: string;
  size: string;
  data_mb: number;
  validity: string;
  price: string;
}

export interface Order {
  reference: string;
  description: string;
  amount: string;
  phone: string;
  status: "pending" | "paid" | "processing" | "delivered" | "failed" | "review" | "refunded";
}

export class ApiError extends Error {
  constructor(public status: number, public data: Record<string, unknown>) {
    super(firstMessage(data) ?? (status === 429 ? "Too many attempts. Wait a minute and try again." : "Something went wrong. Please try again."));
  }
}

function firstMessage(data: Record<string, unknown>) {
  const value = data.detail ?? Object.values(data)[0];
  return Array.isArray(value) ? String(value[0]) : typeof value === "string" ? value : undefined;
}

const BASE = import.meta.env.VITE_API_URL ?? "/api";

async function request<T>(path: string, body?: unknown, method = body ? "POST" : "GET"): Promise<T> {
  let response: Response;
  try {
    response = await fetch(BASE + path, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, { detail: "Cannot reach the server. Check your connection." });
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new ApiError(response.status, data);
  return data as T;
}

export const api = {
  bundles: () => request<Bundle[]>("/bundles/"),
  checkout: (body: { bundle: number; phone: string; email: string; confirm_network: boolean }) =>
    request<{ authorization_url: string; reference: string }>("/checkout/", body),
  order: (reference: string) => request<Order>(`/orders/${encodeURIComponent(reference)}/`),
  verify: (reference: string) => request<Order>(`/orders/${encodeURIComponent(reference)}/verify/`, undefined, "POST"),
};
