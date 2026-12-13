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
