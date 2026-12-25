import { useState, type FormEvent } from "react";
import { Check, Signal } from "lucide-react";
import { Button } from "@/components/ui/button";
import { toLocalPhone } from "@/lib/ghana";

export function Hero({ onStart }: { onStart: (phone: string) => void }) {
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");

  function submit(event: FormEvent) {
    event.preventDefault();
    const local = toLocalPhone(phone);
    if (!local) return setError("Enter a valid Ghana number, e.g. 024 123 4567.");
    setError("");
    onStart(local);
  }

  return (
    <section className="overflow-hidden bg-gradient-to-br from-white via-sand to-orange-100">
      <div className="mx-auto grid max-w-6xl items-center gap-10 px-5 py-16 md:grid-cols-2 md:py-24 [&>*]:min-w-0">
        <div>
          <h1 className="text-5xl font-bold leading-[1.02] md:text-7xl">Data built for every network.</h1>
          <p className="mt-5 max-w-md text-lg text-neutral-700">Buy bundles for yourself or someone else, anywhere in Ghana. No account needed.</p>
          <form onSubmit={submit} className="mt-8 flex max-w-md gap-2 rounded-lg bg-white p-1.5 shadow-lg">
            <input type="tel" inputMode="tel" autoComplete="tel" aria-label="Phone number" value={phone}
              onChange={(e) => setPhone(e.target.value)} placeholder="Enter a phone number"
              className="min-w-0 flex-1 px-3 outline-none" />
            <Button type="submit">Get data</Button>
          </form>
          {error && <p role="alert" className="mt-2 text-sm text-red-700">{error}</p>}
        </div>

        {/* Illustration drawn in CSS: no image files needed */}
        <div aria-hidden className="relative mx-auto h-[24rem] w-full max-w-sm">
          <div className="absolute left-2 top-16 h-44 w-72 -rotate-12 rounded-2xl bg-gradient-to-br from-neutral-800 to-black p-5 text-white shadow-2xl">
            <Signal className="size-7 text-brand" />
            <p className="mt-16 font-semibold tracking-widest">DATANETGH</p>
          </div>
          <div className="absolute right-2 top-0 h-[23rem] w-48 rotate-6 rounded-[2.2rem] border-[7px] border-ink bg-white p-4 shadow-2xl">
            <div className="mx-auto h-1.5 w-14 rounded-full bg-neutral-200" />
            <div className="mt-10 grid place-items-center gap-3 text-center">
              <span className="grid size-16 place-items-center rounded-full bg-green-100 text-green-700"><Check className="size-8" /></span>
              <p className="font-bold">Payment received</p>
              <p className="text-xs text-neutral-500">Your bundle is on its way</p>
            </div>
            <div className="mt-8 space-y-2">
              <div className="h-9 rounded-lg bg-sand" /><div className="h-9 rounded-lg bg-sand" />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
