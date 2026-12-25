import { useState, type FormEvent } from "react";
import { OrderStatus } from "./OrderStatus";
import { Button } from "@/components/ui/button";
import { api, ApiError, type Order } from "@/lib/api";

export function TrackOrder() {
  const [reference, setReference] = useState("");
  const [order, setOrder] = useState<Order>();
  const [error, setError] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setOrder(undefined);
    try {
      setOrder(await api.order(reference.trim().toUpperCase()));
    } catch (e) {
      setError(e instanceof ApiError && e.status === 404 ? "No order has that reference." : (e as Error).message);
    }
  }

  return (
    <section id="track" className="bg-ink text-white">
      <div className="mx-auto grid max-w-6xl gap-10 px-5 py-16 md:grid-cols-2 [&>*]:min-w-0">
        <div>
          <h2 className="text-4xl font-bold">Where's my data?</h2>
          <p className="mt-3 max-w-sm text-white/70">Enter the reference from your payment to see where your order is.</p>
        </div>
        <div>
          <form onSubmit={submit} className="flex gap-2">
            <input aria-label="Order reference" required value={reference} onChange={(e) => setReference(e.target.value)}
              placeholder="DN-…" className="min-w-0 flex-1 rounded-md bg-white px-4 text-ink outline-brand" />
            <Button type="submit">Track</Button>
          </form>
          <div className="mt-4" aria-live="polite">
            {error && <p className="text-orange-300">{error}</p>}
            {order && <OrderStatus order={order} />}
          </div>
        </div>
      </div>
    </section>
  );
}
