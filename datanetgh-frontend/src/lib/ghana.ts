import type { NetworkCode } from "./api";

export const NETWORKS: { code: NetworkCode; name: string; dot: string; accent: string }[] = [
  { code: "mtn", accent: "#ffd633", name: "MTN", dot: "bg-yellow-400" },
  { code: "telecel", accent: "#ff8f87", name: "Telecel", dot: "bg-red-600" },
  { code: "airteltigo", accent: "#9db8ff", name: "AirtelTigo", dot: "bg-blue-700" },
];

const PREFIXES: Record<NetworkCode, string[]> = {
  mtn: ["024", "025", "053", "054", "055", "059"],
  telecel: ["020", "050"],
  airteltigo: ["026", "027", "056", "057"],
};

export function toLocalPhone(raw: string): string | null {
  const match = raw.replace(/[\s\-()]/g, "").match(/^(?:\+233|233|0)([25]\d{8})$/);
  return match ? `0${match[1]}` : null;
}

export function detectNetwork(phone: string): NetworkCode | undefined {
  return NETWORKS.find((n) => PREFIXES[n.code].includes(phone.slice(0, 3)))?.code;
}

export const cedis = (amount: string | number) => `GH₵ ${Number(amount).toFixed(2)}`;
