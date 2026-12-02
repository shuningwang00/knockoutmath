import EnquirySection from "@/components/enquiry-section";
import FadeIn from "@/components/fade-in";
import type { BlogPost } from "@/lib/blog/types";

function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-SG", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default function BlogPostLayout({ post }: { post: BlogPost }) {
  return (
    <div>
      <section className="section-y bg-white">
        <div className="mx-auto w-full max-w-3xl px-4 md:px-6">
          <FadeIn>
            <p className="text-sm font-semibold text-zinc-400">{formatDate(post.publishedAt)}</p>

            <h1 className="mt-4 text-3xl font-black tracking-tight text-black md:text-4xl lg:text-5xl">
              {post.title}
            </h1>

            {post.lead && (
              <p className="mt-6 text-lg font-semibold text-zinc-700 md:text-xl">{post.lead}</p>
            )}

            <div className="mt-10 space-y-10">
              {post.sections.map((section, i) => (
                <article key={i}>
                  {section.heading && (
                    <h2 className="text-xl font-black tracking-tight text-black md:text-2xl">
                      {section.heading}
                    </h2>
                  )}

                  {section.subheading && (
                    <h3 className="mt-6 text-base font-bold text-black">{section.subheading}</h3>
                  )}

                  {section.paragraphs?.map((p, j) => (
                    <p key={j} className="mt-4 text-base leading-relaxed text-zinc-700">
                      {p}
                    </p>
                  ))}

                  {section.callout && (
                    <p className="mt-4 text-base leading-relaxed text-zinc-700">
                      <strong className="text-black">What this means for your child: </strong>
                      {section.callout}
                    </p>
                  )}

                  {section.numberedItems?.map((item, j) => (
                    <div key={j} className="mt-6">
                      <h3 className="text-base font-bold text-black">
                        {j + 1}. {item.heading}
                      </h3>
                      {item.paragraphs.map((p, k) => (
                        <p key={k} className="mt-3 text-base leading-relaxed text-zinc-700">
                          {p}
                        </p>
                      ))}
                    </div>
                  ))}

                  {section.bullets && (
                    <ul className="mt-4 space-y-3">
                      {section.bullets.map((bullet, j) => (
                        <li key={j} className="flex gap-2 text-base leading-relaxed text-zinc-700">
                          <span className="mt-1 text-orange-500">•</span>
                          <span>
                            <strong className="text-black">{bullet.bold}</strong> {bullet.body}
                          </span>
                        </li>
                      ))}
                    </ul>
                  )}
                </article>
              ))}
            </div>
          </FadeIn>
        </div>
      </section>

      <EnquirySection />
    </div>
  );
}
