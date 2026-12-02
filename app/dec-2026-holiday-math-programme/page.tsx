import Link from "next/link";
import EnquirySection from "@/components/enquiry-section";
import FadeIn from "@/components/fade-in";
import { createPageMetadata } from "@/lib/seo";

export const metadata = createPageMetadata({
  title: "Dec 2026 P6 Math Booster Programme | Free Holiday Class | Knockout Math",
  description:
    "Free P6 Math Booster Programme this December — for P5 students going to P6 in 2027. Covers Fractions, Percentage, and Word Problems. 9 Dec, 10am–12pm at Beauty World Centre. Limited slots.",
  path: "/dec-2026-holiday-math-programme/",
});

export default function DecHolidayMathProgrammePage() {
  return (
    <div>
      <section className="border-b border-zinc-200 bg-black">
        <FadeIn className="mx-auto w-full max-w-6xl px-4 py-10 md:px-6 md:py-14">
          <p className="font-heading text-sm font-bold uppercase tracking-[0.2em] text-orange-500">
            #KOM December Holiday Programmes
          </p>
          <h1 className="font-heading mt-3 text-4xl font-black uppercase tracking-tight text-white md:text-6xl">
            December 2026
          </h1>
          <p className="font-body mt-4 max-w-xl text-base leading-relaxed text-zinc-400">
            P6 Math Booster Programme for P5 students going to P6 in 2027.
          </p>
        </FadeIn>
      </section>

      <section className="section-y bg-white">
        <FadeIn className="mx-auto w-full max-w-4xl px-4 md:px-6">
          <div className="grid gap-8 md:grid-cols-2">
            <div className="rounded-2xl border border-zinc-200 p-8">
              <h2 className="font-heading text-lg font-black uppercase tracking-tight text-black">
                Topics Covered
              </h2>
              <ul className="mt-5 space-y-3">
                {["Fractions", "Percentage", "Word Problems"].map((topic) => (
                  <li key={topic} className="flex items-center gap-3">
                    <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-orange-100 text-orange-500">
                      <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                        <path d="M2 6l3 3 5-5" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"/>
                      </svg>
                    </span>
                    <span className="font-body text-base font-semibold text-zinc-800">{topic}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-2xl border border-zinc-200 p-8">
              <h2 className="font-heading text-lg font-black uppercase tracking-tight text-black">
                Objectives
              </h2>
              <ul className="mt-5 space-y-4">
                <li className="flex gap-3">
                  <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-orange-100 text-orange-500">
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                      <path d="M2 6l3 3 5-5" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </span>
                  <span className="font-body text-base leading-relaxed text-zinc-700">
                    Strengthen core concepts and problem interpretation skills.
                  </span>
                </li>
                <li className="flex gap-3">
                  <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-orange-100 text-orange-500">
                    <svg width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true">
                      <path d="M2 6l3 3 5-5" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"/>
                    </svg>
                  </span>
                  <span className="font-body text-base leading-relaxed text-zinc-700">
                    Multi-step problem solving skills and when to apply appropriate strategies.
                  </span>
                </li>
              </ul>
            </div>
          </div>

          <div className="mt-10 rounded-2xl bg-zinc-950 p-8 text-center">
            <span className="font-heading inline-block rounded-full bg-orange-500 px-5 py-2 text-sm font-black uppercase tracking-[0.12em] text-white">
              Complimentary &mdash; Limited Slots Only
            </span>
            <p className="font-heading mt-6 text-4xl font-black uppercase tracking-tight text-white md:text-5xl">
              9 December
            </p>
            <p className="font-heading mt-2 text-2xl font-bold uppercase tracking-tight text-orange-400 md:text-3xl">
              10am &ndash; 12pm
            </p>
            <p className="font-body mt-3 text-base text-zinc-400">
              Beauty World Centre, #03-38
            </p>
            <Link
              href="https://wa.me/6584760600"
              target="_blank"
              rel="noopener noreferrer"
              className="font-heading mt-8 inline-flex rounded-full bg-orange-500 px-8 py-3.5 text-sm font-bold uppercase tracking-[0.12em] text-white transition hover:bg-orange-600"
            >
              Register interest
            </Link>
            <p className="font-body mt-4 text-xs text-zinc-500">
              WhatsApp us at +65 8476 0600 or click above to register.
            </p>
          </div>
        </FadeIn>
      </section>

      <EnquirySection />
    </div>
  );
}
