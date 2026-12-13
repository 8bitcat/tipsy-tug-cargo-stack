// Köpen i appen (konceptets betalplan): vilka produkter som finns och vad som är köpt.
// Det köpta sparas för sig (tipsytug.kop), inte i sparfilen, så att «Börja om» aldrig tar bort ett köp.
// Alla öar går att klara gratis med skicklighet. Köpen ger hjälp (ångra-drag, räddningsbojar), båtdelar snabbare och
// nya båtar. Inga annonser, ingen spårning.
import { save, persist, finishBuildNow } from './state.js';
export const KOP_KEY = 'tipsytug.kop';

// usd = reservpriset som visas tills StoreKit har svarat (StoreKit visar spelarens egen valuta)
export const PRODUCTS = {
  fleet: { once: true, usd: '$8.99', sek: '89 kr', name: 'Kaptensflottan', desc: 'Tre nya båtar (pråm, katamaran, ångbåt) och dubbla mynt för alltid', icon: 'boat' },
  yard: { once: true, usd: '$4.99', sek: '49 kr', coins: 3000, name: 'Varvspaketet', desc: 'Bredare däck, köl med barlast och 3 000 mynt', icon: 'wrench' },
  buoy: { usd: '$1.99', sek: '19 kr', undos: 10, buoys: 5, name: 'Räddningsboj', desc: '10 ångra-drag och 5 räddningsbojar som fångar en sak som ramlar i', icon: 'buoy' },
};
export const ORDER = ['fleet', 'yard', 'buoy'];

function read() { try { const k = JSON.parse(localStorage.getItem(KOP_KEY) || '{}'); return { own: k.own || {}, tx: k.tx || [] }; } catch { return { own: {}, tx: [] }; } }
export const kop = read();
export function persistKop() { try { localStorage.setItem(KOP_KEY, JSON.stringify(kop)); } catch { /* ingen lagring */ } }
export const owns = (k) => !!kop.own[k];

// ger köpet; → true om något nytt gavs
export function grantProduct(k) {
  const p = PRODUCTS[k];
  if (!p) return false;
  if (p.once && kop.own[k]) return false;
  if (p.once) kop.own[k] = true;
  if (p.undos) save.undos += p.undos;
  if (p.buoys) save.buoys += p.buoys;
  if (p.coins) save.coins += p.coins;
  if (k === 'yard') {
    // bredare däck och köl: ett steg upp var (högst 3), och ett pågående bygge blir klart direkt
    finishBuildNow();
    save.up.deck = Math.min(3, (save.up.deck | 0) + 1);
    save.up.keel = Math.min(3, (save.up.keel | 0) + 1);
  }
  persist();
  persistKop();
  return true;
}
