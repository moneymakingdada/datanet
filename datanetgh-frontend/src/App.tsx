import { useState } from "react";
import { Catalog } from "@/components/site/Catalog";
import { CheckoutDialog } from "@/components/site/CheckoutDialog";
import { Header } from "@/components/site/Header";
import { Hero } from "@/components/site/Hero";
import { PaymentCallback } from "@/components/site/PaymentCallback";
import { Audiences, Faq, Footer, Highlights, HowItWorks, NetworkStrip } from "@/components/site/Sections";
import { TrackOrder } from "@/components/site/TrackOrder";
import type { Bundle } from "@/lib/api";
import { detectNetwork } from "@/lib/ghana";

const toCatalog = () => document.getElementById("bundles")?.scrollIntoView();

export default function App() {
  const [network, setNetwork] = useState<string>("mtn");
  const [phone, setPhone] = useState("");
  const [selected, setSelected] = useState<Bundle>();

  if (window.location.pathname.startsWith("/payment/callback")) {
    return <><Header /><PaymentCallback /><Footer /></>;
  }

  return (
    <>
      <Header />
      <main>
        <Hero onStart={(number) => { setPhone(number); setNetwork(detectNetwork(number) ?? network); toCatalog(); }} />
        <NetworkStrip />
        <Catalog network={network} onNetwork={setNetwork} onBuy={setSelected} />
        <Audiences onPick={toCatalog} />
        <HowItWorks />
        <Highlights />
        <TrackOrder />
        <Faq />
      </main>
      <Footer />
      {selected && <CheckoutDialog bundle={selected} initialPhone={phone} onClose={() => setSelected(undefined)} />}
    </>
  );
}
