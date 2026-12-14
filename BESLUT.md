# Beslut (Carl frågas inte – rekommenderat val, en rad per beslut)

- 2026-12-13 Namnet «Tipsy Tug: Cargo Stack» var ledigt och är reserverat: io.eightbitcat.tipsytug, Apple ID 6846880727. Statistiknamn `tipsytug`, sparnycklar `tipsytug.*`, server `tipsytug.8bitcat.io`. App ID-namnet hos Apple får inte innehålla kolon, så det heter «Tipsy Tug Cargo Stack» där (ny-app.mjs rensar tecknen).
- 2026-12-13 Sessionen heter `tipsy-tug-cargo-stack-9f` (ListAgents). En andra session (`-b2`) startade samtidigt och fick besked om att lämna spåret.
- 2026-12-13 Appskalet (köp, notiser, statistik, betygsfrågan, självuppdatering, vänner/server, hemmabygget i WSL, ASC-verktygen) kopieras från Greenhouse Grid Logic (HEAD 21103d3), som gick hela vägen till TestFlight i dag. Spelet, fysiken och all grafik är nya.
- 2026-12-13 Stående skärm, sett från sidan: ett staplingstorn är högt och smalt. Heltalsskala, ca 235 × 510 spelpixlar på iPhone.
- 2026-12-13 Pixelgrafiken ritas av Claude i kod (Python/Pillow), uppdelad på tre samtidiga grafiker efter docs/GRAFIK-SPEC.md och en gemensam palett kring konceptets fem färger: A miljön, B båtar/last/figurer, C gränssnittet med tre egna typsnitt. Grafikkortets AI används till musik och ljud (samma val som Greenhouse: handritade pixlar blir renare, går att animera och lastens storlek måste stämma exakt med fysiken).
- 2026-12-13 Båtarna byggs av akter + kaklad mittbit + för, så att «bredare däck» syns som ett längre skrov.
- 2026-12-13 Guiden är hamnkapten Kajsa (egen figur).
- 2026-12-13 Namnet under ikonen på hemskärmen (CFBundleDisplayName) är «Tipsy Tug», eftersom hela namnet kortas av iOS.
- 2026-12-14 AI-ljudet (ACE-Step 3 låtar, Stable Audio 28 ljud) står som gpu:28 / job-000031 i grafikkortskön och startades fristående (ai-ljud/tt_start.cmd); kedjan väntar själv på sin tur. Spelet har syntljud som reserv tills filerna finns.
- 2026-12-14 Bygge 1 skickas med syntljuden: AI-ljudjobbet har ~9 ljudjobb före sig i grafikkortskön (flera timmar). Ljudfilerna går ut som självuppdatering (tools/slapp.mjs) när de är klara – ingen ny App Store-version behövs.
- 2026-12-14 Krängningsmätaren visar vinkeln 1:1 (tavlans färger gäller ±30°), som grafikern ritat den.
- 2026-12-14 Köpen: Kaptensflottan $8.99, Varvspaketet $4.99, Räddningsboj $1.99 (betalplanen, USA som basland). Lönen för en tur utan stjärnor betalas ändå för det som kom fram (minus halva värdet av det som föll i).
- 2026-12-14 Webben och integritetssidan: publikt repo 8bitcat/tipsy-tug-cargo-stack med GitHub Pages (som de andra spelen). Lokala grenen heter master och pushas till main.
- 2026-12-14 Servern tipsytug.8bitcat.io: Cloudflare Worker på gratisnivån (som de andra spelen), servertestet godkänt mot workers.dev-adressen medan DNS för egna domänen slog igenom.
- 2026-12-14 App Store: kategori Games → Puzzle + Casual, 4+, gratis, alla länder utom Kina, undertitel «Stack cargo, ride the waves» / «Stapla lasten, trotsa vågorna».
- 2026-12-14 Bygge 1 har knappraden 8 px för lågt på iPad (texterna «Vrid»/«Ångra» kapas). Rättat i js/play.js efter att bygget kopierat webbkoden; går ut som självuppdatering 1.0.1 med ljudet, butiksbilderna tas med rättningen.
- 2026-12-14 Bygge 2 fastnade i PROCESSING hos Apple (>75 min, utan fel). Café Tycoons uppladdning samtidigt står likadant, alltså långsamt hos Apple. Bygger inte om; väntar på VALID och skickar in med bygge 2.
- 2026-12-14 07:10 Kontrolltornet «Pusha alla»: 1.0 bygge 2 står WAITING_FOR_REVIEW sedan 03:47. Nästa steg är Apples granskning; ljud-OTA 1.0.1 väntar på gpu-kön (job-000031, plats 11). Inget nytt bygge behövs (ljudet går via självuppdatering).
