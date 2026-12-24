// Checks every SALT Online Store link in the built site: `npm run build && npm run check:store`.
// Fails when a page is missing, a product is sold out, or a linked collection is empty.
import fs from 'node:fs';
import path from 'node:path';

const links = new Map(); // store path → a page that uses it
(function walk(d) {
  for (const f of fs.readdirSync(d)) {
    const p = path.join(d, f);
    if (fs.statSync(p).isDirectory()) { walk(p); continue; }
    if (!p.endsWith('.html')) continue;
    for (const [, url] of fs.readFileSync(p, 'utf8').matchAll(/href="(https:\/\/(?:www\.)?saltonlinestore\.com[^"]*)"/g)) {
      const { pathname } = new URL(url.replace(/&amp;/g, '&'));
      if (!links.has(pathname)) links.set(pathname, path.relative('dist', p));
    }
  }
})(path.resolve('dist'));

let bad = 0;
for (const [pathname, page] of links) {
  const url = `https://www.saltonlinestore.com${pathname}`;
  let problem = '';
  try {
    const res = await fetch(url);
    if (!res.ok) problem = `HTTP ${res.status}`;
    else if (pathname.startsWith('/products/') && !(await (await fetch(`${url}.js`)).json()).available) problem = 'sold out';
    else if (pathname.startsWith('/collections/') && !(await (await fetch(`${url}/products.json?limit=1`)).json()).products.length) problem = 'empty collection';
  } catch (e) { problem = e.message; }
  if (problem) { bad++; console.log(`  ✗ ${pathname}: ${problem} (linked from ${page})`); }
}
console.log(`\nChecked ${links.size} store links: ${bad} with problems.`);
process.exit(bad ? 1 : 0);
