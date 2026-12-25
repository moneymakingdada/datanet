import { useEffect, useState } from "react";
import { BundleCard } from "./BundleCard";
import { api, type Bundle } from "@/lib/api";
import { NETWORKS } from "@/lib/ghana";
import { cn } from "@/lib/utils";

interface Props {
  network: string;
  onNetwork: (code: string) => void;
  onBuy: (bundle: Bundle) => void;
}

export function Catalog({ network, onNetwork, onBuy }: Props) {
  const [bundles, setBundles] = useState<Bundle[]>();
  const [error, setError] = useState("");

  function load() {
    setError("");
    api.bundles().then(setBundles).catch((e: Error) => setError(e.message));
  }
  useEffect(load, []);

  const shown = bundles?.filter((b) => b.network === network);

  return (
    <section id="bundles" className="mx-auto max-w-6xl px-5 py-20">
      <h2 className="text-center text-4xl font-bold">Pick your bundle.</h2>
      <p className="mt-3 text-center text-neutral-600">Choose a network, choose a size, pay with mobile money or card.</p>

      <div className="mt-8 flex flex-wrap justify-center gap-2" role="group" aria-label="Network">
        {NETWORKS.map((n) => (
          <button
            key={n.code}
            aria-pressed={network === n.code}
            onClick={() => onNetwork(n.code)}
            className={cn("flex items-center gap-2 rounded-full border px-5 py-2 text-sm font-semibold",
              network === n.code ? "border-ink bg-ink text-white" : "border-black/15 hover:border-ink")}
          >
            <span className={cn("size-2.5 rounded-full", n.dot)} />
            {n.name}
          </button>
        ))}
      </div>

      {error ? (
        <div role="alert" className="mt-10 text-center">
          <p className="text-neutral-600">We couldn't load the bundles. {error}</p>
          <button onClick={load} className="mt-3 font-semibold text-brand underline">Try again</button>
        </div>
      ) : !shown ? (
        <p className="mt-10 text-center text-neutral-500">Loading bundles…</p>
      ) : shown.length === 0 ? (
        <p className="mt-10 text-center text-neutral-500">No bundles for this network right now.</p>
      ) : (
        <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {shown.map((b) => <BundleCard key={b.id} bundle={b} onBuy={onBuy} />)}
        </div>
      )}
    </section>
  );
}
