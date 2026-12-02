import type { MetadataRoute } from "next";
import { SITE_URL, allSitePages } from "@/lib/site";
import { blogPosts } from "@/lib/blog/posts";

export default function sitemap(): MetadataRoute.Sitemap {
  const now = new Date();

  const staticPages: MetadataRoute.Sitemap = allSitePages.map((page) => ({
    url: new URL(page.href, SITE_URL).toString(),
    lastModified: now,
    changeFrequency: "weekly",
    priority: page.href === "/" ? 1 : 0.8,
  }));

  const blogPages: MetadataRoute.Sitemap = [
    {
      url: `${SITE_URL}/blog/`,
      lastModified: now,
      changeFrequency: "weekly",
      priority: 0.7,
    },
    ...blogPosts.map((post) => ({
      url: `${SITE_URL}/${post.slug}/`,
      lastModified: new Date(post.publishedAt),
      changeFrequency: "monthly" as const,
      priority: 0.6,
    })),
  ];

  return [...staticPages, ...blogPages];
}
