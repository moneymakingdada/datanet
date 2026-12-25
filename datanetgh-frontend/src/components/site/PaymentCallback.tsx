import { useEffect, useState } from "react";
import { OrderStatus } from "./OrderStatus";
import { api, type Order } from "@/lib/api";

export function PaymentCallback() {
  const params = new URLSearchParams(window.location.search);
  const reference = params.get("reference") ?? params.get("trxref");
  const [order, setOrder] = useState<Order>();
  const [error, setError] = useState(reference ? "" : "This link has no payment reference.");

  useEffect(() => {
    if (!reference) return;
    let timer: number;
    let stopped = false;
    let tries = 0;
    // Mobile money approval can lag, so keep checking for about 3 minutes.
    async function check() {
      try {
        const result = await api.verify(reference!);
        if (stopped) return;
        setOrder(result);
        setError("");
        if (result.status !== "pending") return;
      } catch (e) {
        if (stopped) return;
        setError((e as Error).message);
      }
      if (++tries < 36) timer = window.setTimeout(check, 5000);
    }
    check();
    return () => { stopped = true; window.clearTimeout(timer); };
  }, [reference]);

  return (
    <main className="mx-auto min-h-[60vh] max-w-md px-5 py-20 text-center">
      <h1 className="mb-6 text-3xl font-bold">Your order</h1>
      <div aria-live="polite">
        {order ? <OrderStatus order={order} /> : !error && <p>Checking your payment…</p>}
        {error && <p className="mt-3 text-red-700">{error}</p>}
      </div>
      <a href="/" className="mt-8 inline-block font-semibold text-brand">← Back to bundles</a>
    </main>
  );
}
