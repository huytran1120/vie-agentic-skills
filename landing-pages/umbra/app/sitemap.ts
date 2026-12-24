import type { MetadataRoute } from "next";

export default function sitemap(): MetadataRoute.Sitemap {
  const origin =
    process.env.NEXT_PUBLIC_SITE_URL || "https://vie-agentic-skills.vercel.app/demos/landing-pages/sites/umbra";
  return [
    { url: new URL("/", origin).href, changeFrequency: "monthly", priority: 1 },
  ];
}
