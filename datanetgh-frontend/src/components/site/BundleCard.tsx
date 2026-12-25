import { CartMorph } from "@/components/ui/cart-morph";
import type { Bundle } from "@/lib/api";
import { cedis, NETWORKS } from "@/lib/ghana";

export function BundleCard({ bundle, onBuy }: { bundle: Bundle; onBuy: (bundle: Bundle) => void }) {
  const network = NETWORKS.find((n) => n.code === bundle.network);
  return (
    <CartMorph
      title={network?.name ?? bundle.network}
      size={bundle.size}
      validity={bundle.validity}
      price={cedis(bundle.price)}
      accent={network?.accent ?? "#bbceff"}
      onCheckout={() => onBuy(bundle)}
    />
  );
}
