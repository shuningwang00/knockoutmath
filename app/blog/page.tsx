import Link from "next/link";
import { blogPosts } from "@/lib/blog/posts";
import { createPageMetadata } from "@/lib/seo";
import FadeIn from "@/components/fade-in";
import EnquirySection from "@/components/enquiry-section";

export const metadata = createPageMetadata({
  title: "Math Tuition Blog | Tips & Insights | Knockout Math",
  description:
    "Expert insights on O Level, A Level, and PSLE Math from Knockout Math's tutors. Study tips, syllabus updates, and exam strategies for Singapore students.",
  path: "/blog/",
});

const POSTS_PER_PAGE = 5;

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-SG", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default async function BlogPage({
  searchParams,
}: {
  searchParams: Promise<{ page?: string }>;
}) {
  const { page: pageParam } = await searchParams;
  const sorted = [...blogPosts].sort(
    (a, b) => new Date(b.publishedAt).getTime() - new Date(a.publishedAt).getTime()
  );

  const totalPages = Math.ceil(sorted.length / POSTS_PER_PAGE);
  const currentPage = Math.min(Math.max(Number(pageParam) || 1, 1), totalPages);
  const start = (currentPage - 1) * POSTS_PER_PAGE;
  const pagePosts = sorted.slice(start, start + POSTS_PER_PAGE);

  return (
    <div>
      <section className="section-y bg-white">
        <div className="mx-auto w-full max-w-3xl px-4 md:px-6">
          <FadeIn>
            <h1 className="text-3xl font-black tracking-tight text-black md:text-4xl lg:text-5xl">
              Blog
            </h1>
            <p className="mt-4 text-base leading-relaxed text-zinc-600">
              Math tips, syllabus updates, and exam strategies from our tutors.
            </p>

            <div className="mt-12 space-y-10">
              {pagePosts.map((post) => (
                <article key={post.slug} className="border-b border-zinc-100 pb-10">
                  <p className="text-sm font-semibold text-zinc-400">{formatDate(post.publishedAt)}</p>
                  <Link href={`/${post.slug}/`} className="group mt-2 block">
                    <h2 className="text-xl font-black tracking-tight text-black transition-colors group-hover:text-orange-500 md:text-2xl">
                      {post.title}
                    </h2>
                  </Link>
                  <p className="mt-3 text-base leading-relaxed text-zinc-600">{post.description}</p>
                  <Link
                    href={`/${post.slug}/`}
                    className="mt-4 inline-block text-sm font-semibold text-orange-500 hover:underline"
                  >
                    Read more →
                  </Link>
                </article>
              ))}
            </div>

            {totalPages > 1 && (
              <div className="mt-12 flex items-center justify-between gap-4">
                {currentPage > 1 ? (
                  <Link
                    href={currentPage === 2 ? "/blog/" : `/blog/?page=${currentPage - 1}`}
                    className="rounded-md border border-zinc-200 px-4 py-2 text-sm font-semibold text-zinc-700 hover:border-orange-500 hover:text-orange-500 transition-colors"
                  >
                    ← Previous
                  </Link>
                ) : (
                  <span />
                )}

                <p className="text-sm text-zinc-400">
                  Page {currentPage} of {totalPages}
                </p>

                {currentPage < totalPages ? (
                  <Link
                    href={`/blog/?page=${currentPage + 1}`}
                    className="rounded-md border border-zinc-200 px-4 py-2 text-sm font-semibold text-zinc-700 hover:border-orange-500 hover:text-orange-500 transition-colors"
                  >
                    Next →
                  </Link>
                ) : (
                  <span />
                )}
              </div>
            )}
          </FadeIn>
        </div>
      </section>

      <EnquirySection />
    </div>
  );
}
