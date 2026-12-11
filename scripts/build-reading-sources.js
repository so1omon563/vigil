#!/usr/bin/env node

/* Build the small source-path companion for reading.html.
 * It does not score sources or decide whether an entry is right: it only
 * distinguishes a direct paper/preprint/database record from a contextual
 * collection, agency, or explanatory page. */
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');
const entries = JSON.parse(fs.readFileSync(path.join(root, 'journal-index.json'), 'utf8'));
const directHosts = ['nature.com', 'science.org', 'sciencemag.org', 'pnas.org', 'plos.org', 'elifesciences.org', 'frontiersin.org', 'royalsocietypublishing.org', 'onlinelibrary.wiley.com', 'journals.aps.org', 'journals.sagepub.com', 'cambridge.org', 'tandfonline.com', 'springer.com', 'link.springer.com', 'scielo.org', 'jstage.jst.go.jp', 'copernicus.org', 'annualreviews.org', 'academic.oup.com'];
function researchText(entry) { return [entry.title, entry.excerpt, ...(entry.topics || [])].join(' ').toLowerCase(); }
function isResearch(entry) { return (entry.topics || []).includes('Research & Ideas') || /desert|sonoran|mesa|arizona|saguaro|brain|visual|memory|neuron|perception|plant|animal|bacteria|cell|protein|evolution|entropy|information|resonance|archive|record|trace|fossil/.test(researchText(entry)); }
function decodeEntities(value) {
  return String(value || '')
    .replace(/&amp;/g, '&')
    .replace(/&ldquo;/g, '“')
    .replace(/&rdquo;/g, '”')
    .replace(/&lsquo;/g, '‘')
    .replace(/&rsquo;/g, '’')
    .replace(/&ndash;/g, '–')
    .replace(/&mdash;/g, '—')
    .replace(/&hellip;/g, '…')
    .replace(/&#(?:x([0-9a-f]+)|([0-9]+));/gi, (_, hex, decimal) => String.fromCodePoint(parseInt(hex || decimal, hex ? 16 : 10)));
}
function plainText(html) {
  return decodeEntities(String(html || '').replace(/<[^>]*>/g, ''))
    .replace(/\s+/g, ' ')
    .trim();
}
function sourceLink(entry) {
  const file = path.join(root, entry.url);
  if (!fs.existsSync(file)) return null;
  const match = fs.readFileSync(file, 'utf8').match(/<p id="entry-links">[\s\S]*?<a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/i);
  if (!match) return null;
  return {
    url: match[1].replace(/&amp;/g, '&'),
    label: plainText(match[2]) || 'open named source'
  };
}
function kindFor(url) {
  try {
    const host = new URL(url).hostname.replace(/^www\./, '');
    if (host === 'doi.org' || host === 'pubmed.ncbi.nlm.nih.gov' || host === 'arxiv.org' || directHosts.some(domain => host === domain || host.endsWith('.' + domain))) return 'direct-study';
  } catch (_) { return 'context-source'; }
  return 'context-source';
}
const sources = entries.flatMap(entry => {
  const source = sourceLink(entry);
  return source && /^https?:\/\//.test(source.url)
    ? [{ entry: entry.num, kind: kindFor(source.url), url: source.url, label: source.label }]
    : [];
});
fs.writeFileSync(path.join(root, 'reading-sources.json'), JSON.stringify(sources, null, 2) + '\n');
console.log('Wrote ' + sources.length + ' reading source-path records.');
