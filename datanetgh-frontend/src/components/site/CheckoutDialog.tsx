import { useEffect, useRef, useState, type FormEvent } from "react";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { api, ApiError, type Bundle } from "@/lib/api";
import { cedis, NETWORKS, toLocalPhone } from "@/lib/ghana";

interface Props {
  bundle: Bundle;
  initialPhone: string;
  onClose: () => void;
}

export function CheckoutDialog({ bundle, initialPhone, onClose }: Props) {
  const ref = useRef<HTMLDialogElement>(null);
  const [phone, setPhone] = useState(initialPhone);
  const [email, setEmail] = useState("");
  const [mismatch, setMismatch] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const network = NETWORKS.find((n) => n.code === bundle.network)?.name ?? bundle.network;

  useEffect(() => ref.current?.showModal(), []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (!toLocalPhone(phone)) return setError("Enter a valid Ghana number, e.g. 024 123 4567.");
    setBusy(true);
    try {
      const { authorization_url } = await api.checkout({ bundle: bundle.id, phone, email, confirm_network: confirmed });
      window.location.assign(authorization_url);
    } catch (e) {
      if (e instanceof ApiError && e.data.confirm_network) setMismatch(e.message.replace(/ Send confirm_network.*$/, ""));
      else setError((e as Error).message);
      setBusy(false);
    }
  }

  const field = "mt-1 w-full rounded-md border border-black/20 px-3 py-2.5 outline-brand";
  return (
    <dialog ref={ref} onClose={onClose} aria-labelledby="checkout-title"
      className="m-auto w-[min(92vw,26rem)] rounded-2xl p-6 backdrop:bg-black/50">
      <button onClick={() => ref.current?.close()} aria-label="Close" className="float-right"><X className="size-5" /></button>
      <h2 id="checkout-title" className="text-2xl font-bold">{network} {bundle.size}</h2>
      <p className="text-neutral-600">{bundle.validity} · {cedis(bundle.price)}</p>
      <form onSubmit={submit} className="mt-5 space-y-4">
        <label className="block text-sm font-medium">
          Number to receive the data
          <input className={field} type="tel" inputMode="tel" autoComplete="tel" required value={phone}
            placeholder="024 123 4567"
            onChange={(e) => { setPhone(e.target.value); setMismatch(""); setConfirmed(false); }} />
        </label>
        <label className="block text-sm font-medium">
          Email for your receipt <span className="font-normal text-neutral-500">(optional)</span>
          <input className={field} type="email" autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        {mismatch && (
          <label className="flex gap-2 rounded-md bg-amber-50 p-3 text-sm">
            <input type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} />
            <span>{mismatch} It is correct.</span>
          </label>
        )}
        {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
        <Button type="submit" className="w-full py-3" disabled={busy || (!!mismatch && !confirmed)}>
          {busy ? "Opening Paystack…" : `Pay ${cedis(bundle.price)}`}
        </Button>
        <p className="text-center text-xs text-neutral-500">Check the number carefully. Payment is handled by Paystack.</p>
      </form>
    </dialog>
  );
}
