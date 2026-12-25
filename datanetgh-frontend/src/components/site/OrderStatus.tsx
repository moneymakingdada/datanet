import type { Order } from "@/lib/api";
import { cedis } from "@/lib/ghana";

const LABELS: Record<Order["status"], string> = {
  pending: "Waiting for payment confirmation",
  paid: "Payment received. Your data will be sent shortly.",
  processing: "Your data is being sent",
  delivered: "Delivered",
  failed: "Payment failed",
  review: "We're checking this order. Contact support with your reference.",
  refunded: "Refunded",
};

export function OrderStatus({ order }: { order: Order }) {
  return (
    <div className="rounded-xl border border-black/10 bg-white p-5 text-left text-ink">
      <p className="font-semibold">{LABELS[order.status]}</p>
      <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
        <dt className="text-neutral-500">Bundle</dt><dd>{order.description}</dd>
        <dt className="text-neutral-500">Number</dt><dd>{order.phone}</dd>
        <dt className="text-neutral-500">Amount</dt><dd>{cedis(order.amount)}</dd>
        <dt className="text-neutral-500">Reference</dt><dd className="break-all">{order.reference}</dd>
      </dl>
    </div>
  );
}
