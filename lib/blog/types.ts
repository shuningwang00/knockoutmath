export type BlogPostBullet = {
  bold: string;
  body: string;
};

export type BlogPostNumberedItem = {
  heading: string;
  paragraphs: string[];
};

export type BlogPostSection = {
  heading?: string;
  subheading?: string;
  paragraphs?: string[];
  callout?: string;
  bullets?: BlogPostBullet[];
  numberedItems?: BlogPostNumberedItem[];
};

export type BlogPost = {
  slug: string;
  title: string;
  lead?: string;
  description: string;
  publishedAt: string;
  sections: BlogPostSection[];
};
