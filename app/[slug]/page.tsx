import { notFound } from "next/navigation";
import { blogPosts, getBlogPost } from "@/lib/blog/posts";
import { createPageMetadata } from "@/lib/seo";
import BlogPostLayout from "@/components/blog-post-layout";
import { breadcrumbJsonLd, articleJsonLd } from "@/lib/structured-data";
import JsonLd from "@/components/json-ld";

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return blogPosts.map((post) => ({ slug: post.slug }));
}

export async function generateMetadata({ params }: Props) {
  const { slug } = await params;
  const post = getBlogPost(slug);
  if (!post) return {};
  return createPageMetadata({
    title: post.title,
    description: post.description,
    path: `/${post.slug}/`,
  });
}

export default async function BlogPostPage({ params }: Props) {
  const { slug } = await params;
  const post = getBlogPost(slug);
  if (!post) notFound();

  return (
    <>
      <JsonLd
        data={breadcrumbJsonLd([
          { name: "Home", href: "/" },
          { name: "Blog", href: "/blog/" },
          { name: post.title, href: `/${post.slug}/` },
        ])}
      />
      <JsonLd data={articleJsonLd(post)} />
      <BlogPostLayout post={post} />
    </>
  );
}
