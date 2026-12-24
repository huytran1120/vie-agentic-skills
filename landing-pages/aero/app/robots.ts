import type { MetadataRoute } from "next";
export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/" },
    sitemap: `${process.env.NEXT_PUBLIC_SITE_URL || "https://vie-agentic-skills.vercel.app/demos/landing-pages/sites/aero"}/sitemap.xml`,
  };
}
