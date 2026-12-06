import Link from "next/link";
import type { Metadata } from "next";
import { Button } from "@/components/ui";

export const metadata: Metadata = {
  title: "PAIR GROUP WORLDWIDE — DevFlow Studio",
  description:
    "A 40-second Facebook promo for Pair Group Worldwide: international friendship pairing across America, Canada, Brazil, Korea, Nigeria, the UK and the world.",
};

export default function PairGroupPage() {
  return (
    <div className="min-h-screen bg-[#070b16] text-[#F4F1EA]">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <Link href="/" className="block">
          <p className="text-[11px] uppercase tracking-[0.32em] text-[#D4AF37]">DevFlow Studio</p>
          <p className="font-display text-xl">PAIR GROUP WORLDWIDE</p>
        </Link>
        <Link href="/videos/new" className="rounded-full bg-[#D4AF37] px-4 py-2 text-sm text-[#0B1C3A]">
          Make another film
        </Link>
      </header>

      <main className="mx-auto max-w-6xl px-6 pb-24 pt-6">
        <p className="text-xs uppercase tracking-[0.32em] text-[#D4AF37]">Studio performance · 9:16 · 40 seconds</p>
        <h1 className="mt-4 max-w-4xl font-display text-4xl leading-[1.08] md:text-6xl">
          One world. Different people. Meaningful connections.
        </h1>
        <p className="mt-5 max-w-2xl text-lg leading-8 text-mist-300">
          Same Yuna Han demonstration language — walk, turn, point, smile, lookbook stills, gold captions — performed
          by the uploaded presenter on the locked Pair Group Worldwide voice-over.
        </p>

        <div className="mx-auto mt-10 max-w-sm overflow-hidden rounded-[28px] border border-[#D4AF37]/30 bg-black shadow-[0_0_80px_rgba(212,175,55,0.12)]">
          <video
            className="aspect-[9/16] w-full"
            src="/demos/pair-group-worldwide-yuna.mp4"
            poster="/campaigns/pair-group-worldwide/yuna-poster.jpg"
            controls
            playsInline
            preload="metadata"
          />
        </div>

        <ol className="mt-12 grid gap-4 md:grid-cols-3">
          {[
            ["1", "UPLOAD YOUR PICTURE"],
            ["2", "GET PAIRED BY THE ADMIN"],
            ["3", "CHAT AND MAKE FRIENDS"],
          ].map(([n, label]) => (
            <li key={n} className="rounded-3xl border border-white/10 bg-white/5 p-6">
              <p className="font-display text-3xl text-[#D4AF37]">{n}</p>
              <p className="mt-2 text-sm font-semibold tracking-wide">{label}</p>
            </li>
          ))}
        </ol>

        <section className="mt-12 rounded-[32px] border border-[#D4AF37]/25 bg-gradient-to-br from-[#0B1C3A] to-[#070b16] p-8 md:p-12">
          <p className="text-xs uppercase tracking-[0.28em] text-[#D4AF37]">PAIR GROUP WORLDWIDE</p>
          <h2 className="mt-3 font-display text-3xl md:text-5xl">JOIN US TODAY!</h2>
          <p className="mt-4 max-w-2xl text-mist-300">
            Whether you are in America, Canada, Brazil, Korea, Nigeria, the UK or anywhere in the world, your next
            friendship could be just one pairing away. Search Pair Group Worldwide on Facebook and ask the admin to
            pair you.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href="/demos/pair-group-worldwide-yuna.mp4" download>
              <Button>Download the Yuna-style MP4</Button>
            </a>
            <a href="/demos/pair-group-worldwide-talking.mp4" download>
              <Button variant="ghost">16:9 talking cut</Button>
            </a>
            <a href="/demos/pair-group-worldwide.mp4" download>
              <Button variant="ghost">Cinematic cut</Button>
            </a>
            <Link href="/">
              <Button variant="ghost">Back to the studio</Button>
            </Link>
          </div>
        </section>
      </main>
    </div>
  );
}
