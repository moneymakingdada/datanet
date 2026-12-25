import { useState } from "react";
import { Menu, Wifi, X } from "lucide-react";

const LINKS = [["Bundles", "/#bundles"], ["How it works", "/#how"], ["Track order", "/#track"], ["FAQ", "/#faq"]];

export function Header() {
  const [open, setOpen] = useState(false);
  return (
    <>
      <p className="bg-ink px-4 py-2 text-center text-xs text-white">
        MTN, Telecel and AirtelTigo bundles. Pay with mobile money or card.
      </p>
      <header className="sticky top-0 z-20 border-b border-black/10 bg-white/95 backdrop-blur">
        <nav className="mx-auto flex h-16 max-w-6xl items-center gap-8 px-5">
          <a href="/" className="flex items-center gap-2 text-xl font-bold tracking-tight">
            <Wifi className="size-5 text-brand" aria-hidden /> Datanetgh
          </a>
          <div className="hidden gap-6 text-sm font-medium md:flex">
            {LINKS.map(([label, href]) => <a key={href} href={href} className="hover:text-brand">{label}</a>)}
          </div>
          <a href="/#bundles" className="ml-auto rounded-md bg-brand px-5 py-2 text-sm font-semibold text-white hover:bg-brand-dark">Buy data</a>
          <button className="md:hidden" aria-label="Menu" aria-expanded={open} onClick={() => setOpen(!open)}>
            {open ? <X /> : <Menu />}
          </button>
        </nav>
        {open && (
          <div className="border-t border-black/10 px-5 py-3 md:hidden">
            {LINKS.map(([label, href]) => <a key={href} href={href} onClick={() => setOpen(false)} className="block py-2 font-medium">{label}</a>)}
          </div>
        )}
      </header>
    </>
  );
}
