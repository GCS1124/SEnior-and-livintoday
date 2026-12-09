// Estimated reading time for a blog post, from its own Markdown body.
// Strips code, links, images, HTML and Markdown symbols, counts the words and divides by
// 200 words per minute (a comfortable, unhurried pace), rounding up. Minimum 1 minute.
export const WORDS_PER_MINUTE = 200;

export function countWords(markdown: string = ''): number {
  const text = markdown
    .replace(/```[\s\S]*?```/g, ' ')          // fenced code
    .replace(/<!--[\s\S]*?-->/g, ' ')          // comments
    .replace(/!\[[^\]]*\]\([^)]*\)/g, ' ')     // images
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')   // links: keep the link text
    .replace(/<[^>]+>/g, ' ')                  // HTML tags
    .replace(/[#>*_`~|=-]+/g, ' ');            // Markdown symbols
  return text.split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).length;
}

export function readingMinutes(markdown: string = ''): number {
  return Math.max(1, Math.ceil(countWords(markdown) / WORDS_PER_MINUTE));
}

export const readingLabel = (markdown: string = '') => `${readingMinutes(markdown)} min read`;
