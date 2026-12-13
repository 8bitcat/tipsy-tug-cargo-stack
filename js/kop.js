// Köpen i appen: vilka produkter som finns och vad som är köpt.
// Det köpta sparas för sig (tipsytug.kop), inte i sparfilen, så att «Börja om» aldrig tar bort ett köp.
// Inget köp låser progressionen i de fria rummen: allt där går att klara utan att betala, och tips kommer gratis
// med tiden. Köpen ger fler banor (Kaktushörnan), tips utan väntan och snabbare tillväxt i växthuset.
import { save, persist } from './state.js';
export const KOP_KEY = 'tipsytug.kop';

// usd = reservpriset som visas tills StoreKit har svarat (StoreKit visar spelarens egen valuta)
export const PRODUCTS = {
  key: { once: true, usd: '$7.99', gives: ['cactus'], name: 'Trädgårdsmästarens nyckel', desc: 'Alla rum, nu och framöver. Tips utan väntan och dubbel tillväxt i växthuset', icon: 'key' },
  cactus: { once: true, usd: '$2.99', name: 'Kaktushörnan', desc: '60 nya banor med kaktusen, som vill stå ifred i solen', icon: 'pot' },
  can: { usd: '$1.99', hints: 15, name: 'Vattenkanna', desc: '15 tips som visar en säker ruta', icon: 'can' },
};
export const ORDER = ['key', 'cactus', 'can'];

function read() { try { const k = JSON.parse(localStorage.getItem(KOP_KEY) || '{}'); return { own: k.own || {}, tx: k.tx || [] }; } catch { return { own: {}, tx: [] }; } }
export const kop = read();
export function persistKop() { try { localStorage.setItem(KOP_KEY, JSON.stringify(kop)); } catch { /* ingen lagring */ } }
// nyckeln ger alla rum
export const owns = (k) => !!kop.own[k] || (k !== 'key' && !!kop.own.key && PRODUCTS.key.gives.includes(k));
export const hasKey = () => !!kop.own.key;
// webben har inga köp: där är allt öppet (window.__test.las = true slår på låset för prov och skärmbilder)
const web = () => { try { return !window.Capacitor?.isNativePlatform?.() && !window.__test?.las && !new URLSearchParams(location.search).has('las'); } catch { return false; } };
export const roomOwned = (k) => owns(k) || web();

// ger köpet; → true om något nytt gavs
export function grantProduct(k) {
  const p = PRODUCTS[k];
  if (!p) return false;
  if (p.once && kop.own[k]) return false;
  if (p.once) kop.own[k] = true;
  if (p.hints) { save.hints += p.hints; persist(); }
  persistKop();
  return true;
}
