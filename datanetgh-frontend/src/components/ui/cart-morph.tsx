// Adapted from Forma UI "Cart Morph": one data bundle per order, so the quantity
// stepper became a remove / checkout pair. Keyframes live in src/index.css.
import { useState, type CSSProperties } from "react";
import { ShoppingBag, Wifi, X } from "lucide-react";
import { cn } from "@/lib/utils";

const PIECES = Array.from({ length: 24 }, (_, i) => i);
const COLORS = ["#fc9", "#acf", "#bfa", "#f9b"];

function Burst() {
  return (
    <div className="pointer-events-none absolute inset-0 motion-reduce:hidden" aria-hidden>
      {PIECES.map((i) => (
        <i
          key={i}
          className="absolute left-1/2 top-1/2 h-2 w-[5px] rounded-[2px] animate-[mxburst_.88s_ease-out_forwards]"
          style={{
            background: COLORS[i % 4],
            "--x": `${Math.cos(i * 2.4) * (72 + i * 3)}px`,
            "--y": `${Math.sin(i * 2.4) * (65 + i * 3)}px`,
          } as CSSProperties}
        />
      ))}
    </div>
  );
}

export interface CartMorphProps {
  title: string;
  size: string;
  validity: string;
  price: string;
  accent: string;
  onCheckout: () => void;
  className?: string;
}

export function CartMorph({ title, size, validity, price, accent, onCheckout, className }: CartMorphProps) {
  const [added, setAdded] = useState(false);
  const [touched, setTouched] = useState(false); // so focus only moves after a click
  const label = `${title} ${size}`;

  function toggle(value: boolean) {
    setTouched(true);
    setAdded(value);
  }

  const button =
    "inline-flex cursor-pointer items-center justify-center gap-1.5 rounded-[10px] border border-white/10 px-3 py-2 text-xs font-medium transition active:scale-95 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-white";
  const main = cn(button, "bg-(--a) text-[#151518] shadow-[inset_0_1px_#ffffff55] hover:brightness-110");

  return (
    <article
      style={{ "--a": accent } as CSSProperties}
      className={cn(
        "relative isolate mx-auto flex h-[278px] w-full max-w-[320px] flex-col justify-between gap-2.5 overflow-hidden rounded-[22px] border border-white/10 bg-[radial-gradient(ellipse_at_50%_40%,#414663,#1b1d26_70%)] p-[18px] text-left text-[13px] tabular-nums text-neutral-50 shadow-[0_15px_34px_#0003,inset_0_1px_#ffffff12]",
        className,
      )}
    >
      <div className="flex items-center gap-2 text-sm font-semibold tracking-tight">
        <ShoppingBag className="size-[17px] text-(--a)" aria-hidden />
        <h3 className="tracking-tight">{title}</h3>
        <span className="ml-auto text-[13px]">{price}</span>
      </div>

      <div className="relative flex min-h-0 flex-1 flex-col items-center justify-center">
        <Wifi
          className="size-20 text-(--a) drop-shadow-[0_12px_10px_#1118] animate-[mxfloat_4s_ease-in-out_infinite]"
          strokeWidth={1}
          aria-hidden
        />
        <p className="text-3xl font-semibold tracking-tighter">{size}</p>
        <p className="text-[11.5px] text-[#b1b1bb]">{validity}</p>
        {added && <Burst />}
      </div>

      <div className="flex items-center justify-center gap-2">
        {added ? (
          <>
            <button type="button" className={cn(button, "bg-white/5 hover:bg-white/10")}
              aria-label={`Remove ${label}`} onClick={() => toggle(false)}>
              <X className="size-4" aria-hidden />
            </button>
            <b className="flex-1 text-center text-[15px] font-semibold animate-[mxin_.5s_both]">In cart</b>
            <button type="button" className={main} autoFocus aria-label={`Checkout ${label}`} onClick={onCheckout}>
              Checkout
            </button>
          </>
        ) : (
          <button type="button" className={cn(main, "flex-1")} autoFocus={touched}
            aria-label={`Add ${label} to cart`} onClick={() => toggle(true)}>
            Add to cart
          </button>
        )}
      </div>
    </article>
  );
}
