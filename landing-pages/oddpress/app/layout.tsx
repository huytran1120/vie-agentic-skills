import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";
const display = localFont({
  src: "./fonts/DelaGothicOne.ttf",
  variable: "--font-display",
  display: "swap",
});
const body = localFont({
  src: "./fonts/Manrope.ttf",
  variable: "--font-body",
  display: "swap",
});
export const metadata: Metadata = {
  keywords: [
    "vie agentic skill",
    "shadcn templates",
    "shadcn/ui landing page",
    "Next.js landing page template",
    "Tailwind CSS landing page",
    "free landing page template",
    "open source",
  ],
  authors: [{ name: "Huy Tran", url: "https://github.com/huytran1120" }],
  creator: "Huy Tran",
  publisher: "VAS · Huy Tran",
  title: "Oddpress — Perfectly off-register",
  description:
    "An imaginary independent print club. A little ink. A happy accident. Make something wonderfully imperfect.",
  metadataBase: new URL("https://vie-agentic-skills.vercel.app/demos/landing-pages/sites/oddpress"),
};
export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable}`}>
      <body>{children}</body>
    </html>
  );
}
