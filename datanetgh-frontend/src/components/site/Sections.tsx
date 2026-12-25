import { ArrowRight, BadgeCheck, CreditCard, GraduationCap, House, Search, Send, Smartphone, Store } from "lucide-react";
import { NETWORKS } from "@/lib/ghana";
import { cn } from "@/lib/utils";

export function NetworkStrip() {
  return (
    <section className="bg-sand py-12 text-center">
      <h2 className="text-3xl font-bold">One shop for all your networks.</h2>
      <ul className="mt-7 flex flex-wrap justify-center gap-x-14 gap-y-4 text-2xl font-bold text-neutral-500">
        {NETWORKS.map((n) => (
          <li key={n.code} className="flex items-center gap-2"><span className={cn("size-3 rounded-full", n.dot)} />{n.name}</li>
        ))}
      </ul>
    </section>
  );
}

export function Audiences({ onPick }: { onPick: () => void }) {
  const items = [
    { Icon: GraduationCap, title: "Students", text: "Stay online for lectures and assignments with a size that fits your budget.", bg: "from-orange-400 to-rose-600" },
    { Icon: House, title: "Family", text: "Send data to a parent or sibling by entering their number at checkout.", bg: "from-emerald-500 to-teal-800" },
    { Icon: Store, title: "Small businesses", text: "Top up the phones your shop depends on, one order at a time.", bg: "from-amber-400 to-orange-700" },
  ];
  return (
    <section className="bg-sand">
      <div className="mx-auto max-w-6xl px-5 py-20">
        <h2 className="text-center text-4xl font-bold">Data for every kind of day.</h2>
        <div className="mt-10 grid gap-5 md:grid-cols-3">
          {items.map(({ Icon, title, text, bg }) => (
            <article key={title}>
              <div className={cn("grid h-48 place-items-center rounded-xl bg-gradient-to-br text-white", bg)}>
                <Icon className="size-16" strokeWidth={1.4} aria-hidden />
              </div>
              <h3 className="mt-4 text-xl font-bold">{title}</h3>
              <p className="mt-1 text-neutral-600">{text}</p>
              <button onClick={onPick} className="mt-3 inline-flex items-center gap-1 font-semibold text-brand">
                See bundles <ArrowRight className="size-4" />
              </button>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

export function HowItWorks() {
  const steps = [
    { Icon: Smartphone, title: "Choose your bundle.", text: "Pick a network and size. The price you see is the price set in our store today.", demo: "Network · Size · Price" },
    { Icon: CreditCard, title: "Pay the way you like.", text: "Checkout runs on Paystack, with mobile money or card.", demo: "Mobile money  or  Card" },
    { Icon: Send, title: "We send your data.", text: "Once payment is confirmed, your order goes into our delivery queue.", demo: "Paid → Delivered" },
    { Icon: Search, title: "Track it any time.", text: "Keep your order reference to check the status whenever you want.", demo: "DN-••••••••" },
  ];
  return (
    <section id="how" className="mx-auto max-w-5xl px-5 py-20">
      <h2 className="text-center text-4xl font-bold">From number to data in four steps.</h2>
      <div className="mt-14 space-y-16">
        {steps.map(({ Icon, title, text, demo }, i) => (
          <div key={title} className="grid items-center gap-8 md:grid-cols-2 md:gap-16">
            <div aria-hidden className={cn("grid h-60 place-items-center rounded-2xl bg-indigo-50", i % 2 && "md:order-2")}>
              <div className="w-56 rounded-xl bg-white p-5 shadow-lg">
                <Icon className="size-7 text-brand" />
                <p className="mt-6 font-semibold">{demo}</p>
                <div className="mt-3 h-2 rounded bg-neutral-100"><div className="h-2 rounded bg-brand" style={{ width: `${(i + 1) * 25}%` }} /></div>
              </div>
            </div>
            <div>
              <h3 className="text-3xl font-bold">{title}</h3>
              <p className="mt-3 max-w-md text-neutral-600">{text}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export function Highlights() {
  const items = [["3", "Networks", "MTN, Telecel and AirtelTigo in one place"], ["0", "Accounts to create", "Just a phone number and a payment"], ["GH₵", "Cedi pricing", "You see the price before you pay"]];
  return (
    <section className="mx-auto max-w-5xl border-t border-black/10 px-5 py-16">
      <h2 className="text-center text-4xl font-bold">Simple by design.</h2>
      <div className="mt-10 grid gap-8 md:grid-cols-3">
        {items.map(([big, label, text]) => (
          <div key={label}>
            <p className="font-semibold">{label}</p>
            <p className="text-5xl font-bold text-brand">{big}</p>
            <p className="mt-2 text-sm text-neutral-600">{text}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

export function Faq() {
  const items = [
    ["Can I buy for someone else?", "Yes. Enter the number that should receive the data."],
    ["What if I typed the wrong number?", "Data sent to a wrong number usually can't be reversed, so check it before paying. Contact us quickly if you notice a mistake."],
    ["I paid but my order still says pending.", "Mobile money confirmation can take a few minutes. Keep your reference and check again."],
    ["Do I need an account?", "No. You only need the recipient's number and a way to pay."],
  ];
  return (
    <section id="faq" className="mx-auto max-w-3xl px-5 py-20">
      <h2 className="flex items-center justify-center gap-3 text-4xl font-bold"><BadgeCheck className="text-brand" aria-hidden /> Good to know.</h2>
      <div className="mt-8 divide-y divide-black/10">
        {items.map(([q, a]) => (
          <details key={q} className="py-4">
            <summary className="cursor-pointer font-semibold">{q}</summary>
            <p className="mt-2 text-neutral-600">{a}</p>
          </details>
        ))}
      </div>
    </section>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-white/10 bg-ink px-5 py-12 text-sm text-white/60">
      <div className="mx-auto flex max-w-6xl flex-wrap justify-between gap-4">
        <p className="text-lg font-bold text-white">Datanetgh</p>
        <p>© {new Date().getFullYear()} Datanetgh. Network names belong to their owners.</p>
      </div>
    </footer>
  );
}
