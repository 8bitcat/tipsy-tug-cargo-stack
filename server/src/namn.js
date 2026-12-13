// Tipsy Tug: Cargo Stack – spelarnamnen. Ingen skriver sitt eget namn: servern hittar på ett namnnummer av vänkoden
// ({a: adjektiv 0–15, v: substantiv 0–6, n: 10–99}) och både servern (pushtexterna) och klienten (vänlistan) gör texten med
// ordlistorna här, t.ex. «Glada Måsen 42» / «Happy Gull 42». Filen har inga beroenden – den kopieras till klienten.
export const ADJ = {
  sv: ['Glada', 'Soliga', 'Sömniga', 'Flitiga', 'Modiga', 'Kloka', 'Busiga', 'Snälla', 'Pigga', 'Lugna', 'Nyfikna', 'Stolta', 'Mjuka', 'Kvicka', 'Blyga', 'Lyckliga'],
  en: ['Happy', 'Sunny', 'Sleepy', 'Busy', 'Brave', 'Wise', 'Cheeky', 'Kind', 'Perky', 'Calm', 'Curious', 'Proud', 'Gentle', 'Quick', 'Shy', 'Lucky'],
};
export const NOUN = {
  sv: ['Måsen', 'Ankaret', 'Fyren', 'Geten', 'Pianot', 'Tunnan', 'Kranen'],
  en: ['Gull', 'Anchor', 'Lighthouse', 'Goat', 'Piano', 'Barrel', 'Crane'],
};

// namnnumret för en vänkod (FNV-1a över koden) – samma kod ger alltid samma namn
export function namnAvKod(kod) {
  let h = 2166136261;
  for (const c of String(kod)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
  return { a: h % 16, v: (h >>> 8) % 7, n: 10 + (h >>> 16) % 90 };
}

// texten för ett namnnummer på språket lang ('sv' | 'en')
export function namnText(namn, lang) {
  const l = lang === 'sv' ? 'sv' : 'en';
  const n = namn || {};
  return `${ADJ[l][n.a] || ADJ[l][0]} ${NOUN[l][n.v] || NOUN[l][0]} ${n.n || 10}`;
}
