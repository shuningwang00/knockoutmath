export type SampleNote = {
  id: string;
  title: string;
  description?: string;
  /** Path under /public, e.g. /resources/sample-notes/sec3-algebra.pdf */
  fileUrl?: string;
};

export type SampleNotePair = {
  topic: string;
  questions: SampleNote;
  answers: SampleNote;
};

export type SampleNoteCategory = {
  id: string;
  title: string;
  description: string;
  programmeHref?: string;
  programmeLinks?: { label: string; href: string }[];
  notes: SampleNote[];
  pairs?: SampleNotePair[];
};

export const resourcesIntro =
  "Explore curated teaching materials from Knockout Math — sample notes, topic summaries, and practice excerpts designed to show how our tutors build understanding step by step. Full class notes and worksheets are available to enrolled students.";

export const sampleNoteCategories: SampleNoteCategory[] = [
  {
    id: "primary",
    title: "Upper Primary Math",
    description: "Upper Primary Math samples for P4–P6 — PSLE preparation, problem sums, and core topics.",
    programmeHref: "/primary-psle-math-tuition/",
    notes: [
      {
        id: "p5-p6-fractions-percentage",
        title: "Fractions & Percentage (P5–P6)",
        description: "Sample class notes for Upper Primary Math — see how we build conceptual understanding across fractions and percentage topics leading into PSLE.",
        fileUrl: "/resources/sample-notes/P5%20to%20P6%20-%20Fractions%20and%20Percentage.pdf",
      },
    ],
  },
  {
    id: "lower-secondary",
    title: "Lower Secondary Math",
    description: "Foundation topics for Sec 1–2 G3 Math — algebra, geometry, and number patterns.",
    programmeHref: "/secondary-math-tuition/",
    notes: [
      {
        id: "prwc-secondary",
        title: "PRWC Sample Notes (Secondary)",
        description: "Sample class notes for Lower Secondary Math — see our structured approach to topics and worked examples.",
        fileUrl: "/resources/sample-notes/prwc-sample-notes-secondary.pdf",
      },
    ],
    pairs: [
      {
        topic: "Algebraic Expansion (Sec 1–2)",
        questions: {
          id: "questions-s1-2-algebraic-expansion",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BQuestions%5D%20KOM%20s1-2%20algebraic%20expansion.pdf",
        },
        answers: {
          id: "answers-s1-2-algebraic-expansion",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BAnswers%5D%20KOM%20s1-2%20algebraic%20expansion.pdf",
        },
      },
      {
        topic: "Proportion (Sec 2)",
        questions: {
          id: "questions-s2-proportion",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BQuestions%5D%20KOM%20S2%20proportion.pdf",
        },
        answers: {
          id: "answers-s2-proportion",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BAnswers%5D%20KOM%20S2%20proportion.pdf",
        },
      },
      {
        topic: "HCF & LCM (Sec 1)",
        questions: {
          id: "questions-s1-hcf-lcm",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20S1%20HCF%20LCM.pdf",
        },
        answers: {
          id: "answers-s1-hcf-lcm",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20S1%20HCF%20LCM.pdf",
        },
      },
      {
        topic: "Simultaneous Linear Inequality (Sec 2)",
        questions: {
          id: "questions-s2-simultaneous-linear-inequality",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20S2%20Simultaneous%20Linear%20Inequality.pdf",
        },
        answers: {
          id: "answers-s2-simultaneous-linear-inequality",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20S2%20Simultaneous%20Linear%20Inequality.pdf",
        },
      },
    ],
  },
  {
    id: "upper-secondary",
    title: "Upper Secondary Math",
    description: "O-Level E-Math and A-Math samples covering core techniques, applications, and exam-style questions.",
    programmeLinks: [
      { label: "E Math", href: "/secondary-e-math-tuition-o-level/" },
      { label: "A Math", href: "/upper-secondary-a-math/" },
    ],
    notes: [],
    pairs: [
      {
        topic: "Inequalities (E Math)",
        questions: {
          id: "questions-em-inequalities",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20EM%20Inequalities.pdf",
        },
        answers: {
          id: "answers-em-inequalities",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20EM%20Inequalities.pdf",
        },
      },
      {
        topic: "Binomial Theorem (A Math)",
        questions: {
          id: "questions-am-binomial-theorem",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20AM%20Binomial%20Theorem.pdf",
        },
        answers: {
          id: "answers-am-binomial-theorem",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20AM%20Binomial%20Theorem.pdf",
        },
      },
      {
        topic: "Differentiation (A Math)",
        questions: {
          id: "questions-am-differentiation",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20AM%20Differentiation.pdf",
        },
        answers: {
          id: "answers-am-differentiation",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20AM%20Differentiation.pdf",
        },
      },
      {
        topic: "Integration (A Math)",
        questions: {
          id: "questions-am-integration",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20AM%20integration.pdf",
        },
        answers: {
          id: "answers-am-integration",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20AM%20integration.pdf",
        },
      },
      {
        topic: "Kinematics (A Math)",
        questions: {
          id: "questions-am-kinematics",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20AM%20kinematics.pdf",
        },
        answers: {
          id: "answers-am-kinematics",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20AM%20kinematics.pdf",
        },
      },
      {
        topic: "Logarithm (A Math)",
        questions: {
          id: "questions-am-logarithm",
          title: "Questions",
          fileUrl: "/resources/sample-notes/%5BSC%5D%20KOM%20AM%20logarithm.pdf",
        },
        answers: {
          id: "answers-am-logarithm",
          title: "Answers",
          fileUrl: "/resources/sample-notes/%5BTC%5D%20KOM%20AM%20logarithm.pdf",
        },
      },
    ],
  },
  {
    id: "jc-h2-math",
    title: "Junior College H2 Math",
    description: "H2 Math samples — vectors, complex numbers, statistics, and pure math topics.",
    programmeHref: "/junior-college-h2-math-tuition/",
    notes: [],
    pairs: [
      {
        topic: "PRWC Practice Set",
        questions: {
          id: "jc-prwc-questions",
          title: "Questions",
          fileUrl: "/resources/sample-notes/JC%20PRWC%20Questions.pdf",
        },
        answers: {
          id: "jc-prwc-answers",
          title: "Answers",
          fileUrl: "/resources/sample-notes/JC%20PRWC%20Answers.pdf",
        },
      },
    ],
  },
];

/** True when at least one category has downloadable notes. */
export function hasSampleNotes() {
  return sampleNoteCategories.some(
    (category) =>
      category.notes.some((note) => note.fileUrl) ||
      (category.pairs && category.pairs.length > 0),
  );
}
