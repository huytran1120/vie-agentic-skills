import type { MetadataRoute } from "next";
export default function sitemap(): MetadataRoute.Sitemap {
  return [
    {
      url: process.env.NEXT_PUBLIC_SITE_URL || "https://vie-agentic-skills.vercel.app/demos/landing-pages/sites/aero",
      changeFrequency: "monthly",
      priority: 1,
    },
  ];
}
