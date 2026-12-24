import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";
const display = localFont({
  src: [
    {
      path: "./fonts/bodoni-moda-latin-standard-normal.woff2",
      style: "normal",
    },
    {
      path: "./fonts/bodoni-moda-latin-standard-italic.woff2",
      style: "italic",
    },
  ],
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
  title: "Veillée — Trust no one. Play together.",
  description:
    "Enter a village of secrets. An immersive, original interpretation of the Werewolf party game.",
  metadataBase: new URL("https://vie-agentic-skills.vercel.app/demos/landing-pages/sites/veillee"),
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable}`}>
      <body>{children}</body>
    </html>
  );
}
