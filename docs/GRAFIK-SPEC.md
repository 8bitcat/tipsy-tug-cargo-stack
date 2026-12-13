# Tipsy Tug: Cargo Stack – grafikspec (2026-12-13)

Grafiken är det som får spelet att sticka ut i en genre full av enkla gratisappar. Hellre färre saker som är riktigt
fina än många slarviga.

## Spelet

En fysikpussel på iPhone, **stående skärm**, sett **från sidan**. Skärgårdsbåten **Tuffis** (en liten röd bogserbåt
med skorsten) ligger vid kajen. En gul hamnkran hänger lasten över båten, en sak i taget: lådor, getter, pianon,
tårtor, fyrlinser, krukväxter. Spelaren flyttar kroken i sidled, vrider saken och släpper den på däck. Båten krängar
efter tyngdpunkten. Sedan kastar man loss och vågorna gungar båten i 15 sekunder. Det som ramlar i sjön plaskar och
är förlorat. I nästa hamn jublar öborna och lasten räknas. Mellan turerna: ett sjökort med 30 öar i tre skärgårdar
och ett varv där båten byggs ut.

**Känslan:** glad, solig, lite komisk skärgård. 16-bitarsstil (SNES-eran), mjuka former, rena färger, tydliga
silhuetter. Lasten är lustig och vickar lite. **Helt egen grafik**: inga figurer, logotyper eller motiv från något
befintligt spel, inga varumärken.

## Teknik (gäller alla)

- Spelet ritar i en canvas med **heltalsskala** (×4–×8), utan utjämning. Skärmen är ca **200–264 px bred och
  400–520 px hög** i spelpixlar (iPhone ≈ 235 × 510). Lasten och båten **roteras** av spelet när båten krängar.
- **PNG med alfakanal, rena pixlar.** Alfa är 0 eller 255, utom där specen uttryckligen säger «halvgenomskinlig».
- **Kontur:** mörk färgad kontur, aldrig ren svart: `ink` #16243a på det mesta, `inkwarm` #4a2a22 på trä och hud.
  Inga konturer inuti stora ytor. Ljuset kommer **uppifrån vänster**.
- **Paletten** står i `tools/pix/common.py` (`P`, kring konceptets #16243a #3a7bb8 #f4ecd6 #d8432f #f5c242).
  Håll dig till den. Enstaka mellantoner får läggas till, inga mjuka gradienter utom där det står (himmel, djupt vatten).
- **Skuggning:** 3–4 toner per yta ur palettens ramper, lite dithering där det passar, blänk uppe till vänster.
- Skriv **generatorskript i Python** (Pillow, Python 3.13) i din egen mapp `tools/pix/<a|b|c>/` med en `build.py`
  som gör om allt. Överst: `import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))`
  och `from common import *`. **Ändra inte `common.py`.** Egna hjälpfunktioner i din egen mapp.
- Allt hamnar under `D:\GamesProjects\tipsy-tug-cargo-stack\assets\<mapp>\`. Du skriver **din egen manifestfil**
  `assets/manifest-<a|b|c>.json` med `write_manifest`. Rör inte de andras mappar eller manifest.
- **Animationer är vågräta remsor**: alla bildrutor lika breda, i en PNG. Manifestet säger `w` (en rutas bredd),
  `h`, `frames`, och `fps` eller `anims`.
- **Granska ditt eget arbete:** spara översiktsbilder med `preview(...)` (förstorade ×4, i `assets/_preview/`) och
  **titta på dem med Read-verktyget**. Rätta det som ser fel ut (otydliga former, brus, trasiga konturer, ansikten
  som inte läses) och titta igen. Minst två granskningsvarv per grupp. Animationer: gör också en GIF
  (`assets/_preview/<namn>.gif`, ×4–×6) och kontrollera att rörelsen är mjuk och att foten inte hoppar.
- Inga texter i bilderna (texten ritas av spelet), utom logotypen.
- Python körs som `python` (Windows, Python 3.13, Pillow finns). Använd inte `-I`.

---

## A. Miljön – `tools/pix/a/`, `assets/manifest-a.json`

### A1. Himmel, hav och horisont – `assets/env/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `sky_1`, `sky_2`, `sky_3` | 8×260 | Himmel, lodrät gradient med dithering, kaklas i sidled. 1 = klar förmiddag (ljusblått → nästan vitt vid horisonten), 2 = eftermiddag (lite varmare, gulvitt vid horisonten), 3 = kväll (blålila → rosa/orange vid horisonten) |
| `sky_storm` | 8×260 | Stormhimmel: grå-blå, tung, ljusare strimma vid horisonten |
| `cloud_a`, `cloud_b`, `cloud_c` | ca 48×16, 32×12, 24×10 | Mjuka sommarmoln (vita med ljusblå skugga undertill) |
| `cloud_storm_a`, `cloud_storm_b` | ca 64×22, 40×16 | Mörka ovädersmoln |
| `sun` | 24×24 | Sol (gul, enkel, mjuk ring) |
| `isles_1`, `isles_2`, `isles_3` | 160×40 | Horisontens öar, **kaklas i sidled** (vänster och höger kant passar ihop), genomskinlig överkant, nederkanten är vattenlinjen. 1 = **Ljusskären**: låga gröna holmar, röda och vita stugor, en flaggstång, lövträd. 2 = **Kobbarna**: kala rundade granithällar i rosagrått, en liten fyr, några tallar. 3 = **Stormskären**: högre mörkare klippor, täta tallar, en kyrka med spira, ljus i fönstren (kvällsljus). Ljust dis-blå ton (de ligger långt bort) |
| `isles_near_1`, `isles_near_2`, `isles_near_3` | 200×56 | Närmare ö till mittplanet (en enda ö, inte kaklad): samma tema men större och tydligare, med båthus/brygga |
| `wave_tile` | 32×6 × 4 rutor | Vågkrön/skumrad som spelet lägger längs vattenytan (vitt skum på `b4`), animerad, kaklas i sidled |
| `glint` | 7×3 × 4 rutor | Solglitter på vattnet |
| `foam` | 12×5 × 4 rutor | Skumtofs runt skrovet där båten möter vattnet |
| `rain` | 32×64 | Regnstrimmor, **halvgenomskinliga**, kaklas (stormturen) |
| `lightning` | 24×80 × 3 rutor | Blixt (gul-vit, kantig) |

Själva vattnet (ytan och djupet) ritar spelet i kod som fyllda vågformer i `b3`–`b8`, så att vågorna följer fysiken.

### A2. Hamnen och kranen – `assets/harbor/`

Lastningen sker vid en kaj i spelarens vänstra kant. Kranen står på kajen och bommen går ut över båten.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `quay` | 72×120 | Kajen sedd från sidan, ställs mot skärmens vänsterkant med nederkanten i vattnet: granitkaj med stenblock, trädäck överst med pollare och en hoprullad tross, en lykta, fendrar (gamla däck) mot vattnet, tång vid vattenlinjen. Kajens däck ligger 64 px ovanför nederkanten, vattenlinjen 28 px ovanför |
| `crane_base` | 32×40 | Kranens fot/vridkrans på kajen (gul, nitad), fotpunkt nederkant mitten |
| `crane_mast` | 16×16 | Kranens torn: gult fackverk (lodräta balkar + kryss), **kaklas lodrätt** |
| `crane_cab` | 32×28 | Kranhytten högst upp på tornet: gul med fönster, en liten lampa, bommen fästs i högerkanten mitt på |
| `crane_boom` | 16×10 | Bommen: gult vågrätt fackverk, **kaklas vågrätt** (spelet lägger den från hytten ut till höger skärmkant) |
| `crane_boom_end` | 10×12 | Bommens spets med trissa |
| `crane_trolley` | 16×9 | Löpkatten som rullar längs bommens undersida (2 hjul, grå/gul) |
| `crane_hook` | 12×14 | Kroken med block (järn, liten röd/vit varningsrand). Linan (1 px, `i4`) ritas av spelet mellan löpkatten och kroken |
| `warehouse` | 56×48 | Pakthus/magasin på kajen (rött trä med vita knutar, stor port), fotpunkt nederkant mitten – ställs bakom kranen |
| `dock_island` | 64×88 | Mottagarens brygga på ön (ställs mot skärmens **högerkant** när båten kommer fram): trä-brygga på stolpar, en liten bod, en flaggstång utan text, kanske en postlåda. Bryggans däck 40 px ovanför nederkanten, vattenlinjen 16 px ovanför |
| `bollard` | 8×8 | Pollare (svart järn) |
| `flag` | 12×16 × 4 rutor | Vimpel som fladdrar (röd/vit, utan text eller landsflagga) |

### A3. Sjökortet – `assets/chart/`

Sjökortet ritas som ett gammalt papperskort uppifrån. Spelet lägger öarna längs en slingrande rutt, 10 öar per skärgård,
och ritar den prickade linjen själv.

| Namn | Storlek | Beskrivning |
|---|---|---|
| `chart_paper` | 64×64 | Sjökortspapper, kräm/gulnat, svaga djupkurvor och ett tunt rutnät, **kaklas i båda led** sömlöst |
| `chart_water_1/2/3` | 64×64 | Samma papper men med svag blåton per skärgård (1 ljusast), kaklas |
| `chart_isle_a` … `chart_isle_f` | 20–34 px | Sex olika små öar uppifrån i kortstil: grön mitt, sandkant, klippor, en stuga som prick. Lite olika former |
| `chart_compass` | 40×40 | Kompassros (kräm, röd nordpil, ingen text eller bokstäver) |
| `chart_mark_done` | 12×14 | Liten röd vimpel på pinne (ön är klar) |
| `chart_mark_next` | 18×18 × 4 rutor | Pulserande gul ring (nästa ö) |
| `chart_mark_lock` | 12×12 | Litet hänglås (ön är låst) |
| `chart_storm` | 20×16 × 2 rutor | Liten åskmolnsymbol (veckans storm) |
| `chart_tug` | 14×10 | Tuffis i miniatyr på kartan, från sidan |
| `chart_monster` | 24×14 | Liten snäll sjöorm/val som dekoration i kortets hav (gammaldags sjökortsstil, vänlig) |

### A4. Varvet – `assets/yard/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `yard_bg` | 200×150 | Varvet: en båtslip som går ner i vattnet, ett rött verkstadsskjul till vänster med öppen port och verktyg på väggen, en liten bockkran, plank i högar, tunnor, en katt som sover på en tunna. Mitten (x 50–180, y 70–125) ska vara ganska tom: där ritar spelet båten på slipen. Himmel överst genomskinlig (spelet lägger `sky_1` bakom) |
| `yard_blocks` | 24×10 | Stöttor/pallbockar som båten vilar på (spelet ställer två under båten) |
| `yard_spark` | 8×8 × 4 rutor | Svetsgnistor (uppgradering pågår) |
| `yard_scaffold` | 40×48 | Byggnadsställning av trä (visas medan en del byggs) |

### A5. Startskärmens bild – `assets/title/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `title_bg` | 240×300 | Startskärmens scen (stående): morgonhamn, himmel överst (lämna översta 100 px lugna: där ligger logotypen), kajen och kranen till vänster, öar i horisonten, Tuffis ligger **inte** med (spelet ritar båten och lasten ovanpå). Vatten i nedre tredjedelen med glitter. Den kan beskäras i sidled på smala skärmar: viktigt innehåll inom x 20–220 |

---

## B. Figurerna, båtarna och lasten – `tools/pix/b/`, `assets/manifest-b.json`

### B1. Båtarna – `assets/boats/` (VIKTIGAST)

Båtarna ses **rakt från sidan, fören åt höger**. Varje båt byggs av tre delar som spelet lägger efter varandra:
`<id>_stern` (aktern, med styrhytten), `<id>_mid` (en skrovbit som **kaklas** vågrätt, så att däcket kan bli längre
när spelaren bygger ut) och `<id>_bow` (fören). **Alla delar är 40 px höga** och linjerna måste passa exakt ihop:

- **Däckets överkant (där lasten står): rad 22.** Ovanför rad 22 får bara styrhytt, skorsten, mast och relingsstöttor
  finnas (relingen är låg, högst 3 px, och genomskinlig mellan stöttorna, så att lasten syns).
- **Vattenlinjen: rad 31.** Under den är skrovet mörkare och lite blågrönt (det ligger under vattnet).
- **Kölen/botten: rad 38–39.**
- Mitten på `_mid` måste kakla sömlöst (vänster och höger kant passar ihop; bara mönster som upprepas var 8:e px).

| Båt | Delar | Beskrivning |
|---|---|---|
| `tug` – **Tuffis** | `tug_stern` 30×40, `tug_mid` 8×40, `tug_bow` 22×40 | Liten knubbig bogserbåt: **rött skrov** (`r2`–`r4`) med en vit rand, svart/mörkblått under vattnet, bildäcksfendrar längs sidan, kräm styrhytt med runda fönster och en liten mässingsklocka i aktern, **hög skorsten** (svart med röd rand) som sticker upp till rad 0. Fören höjer sig lite (glad, rundad bogserbåtsnos med en tjock fender) men däcket fram till fören är plant på rad 22. Styrhyttens tak ligger ca rad 8. Charmig och lite tecknad |
| `barge` – **Pråmen** | `barge_stern` 18×40, `barge_mid` 8×40, `barge_bow` 14×40 | Lång, platt pråm: mörkgrönt skrov med rostfläckar, låg kant, en pytteliten styrkur i aktern (bara till rad 12), en trälår. Ser stabil och tung ut |
| `cat` – **Katamaranen** | `cat_stern` 22×40, `cat_mid` 8×40, `cat_bow` 18×40 | Vit/blå katamaran: däcket vilar på två skrov (det bakre skrovet syns lite förskjutet och mörkare), luftig, en liten mast med vimpel och en solsegelhytt i aktern. Modern och lätt |
| `steam` – **Ångbåten** | `steam_stern` 34×40, `steam_mid` 8×40, `steam_bow` 22×40 | Gammal skärgårdsångare: krämvitt skrov med mörkgrön rand, **skovelhjulshus** i aktern, hög smal skorsten (svart med röd ring) till rad 0, mässingsdetaljer. Nostalgisk |

Dessutom:
| Namn | Storlek | Beskrivning |
|---|---|---|
| `keel_1`, `keel_2`, `keel_3` | 40×10 | Barlastkölen som hänger under skrovet (ritas under rad 39, centrerad under båten): 1 liten järnköl, 2 större med blyklump, 3 stor blank köl med två vikter. Ses under vattnet, så lite blågrön ton |
| `smoke` | 10×10 × 6 rutor | Rökpuff från skorstenen (växer, ljusnar, löses upp) |
| `wake` | 24×8 × 4 rutor | Svallvåg bakom aktern när båten går |

Gör en översiktsbild där varje båt är ihopsatt med 6 och med 12 `_mid`-bitar, så att du ser att skarvarna inte syns.

### B2. Lasten – `assets/cargo/` (VIKTIGT: storlekarna styr fysiken)

Varje sak är en bild där **saken fyller sin fysiska form**: nederkanten är rad h-1 och sidorna går ut till kanterna
(spelet använder bildens storlek som kollisionsform). Formen står i tabellen. Ingen skugga under saken. Varje sak får
en remsa med **2 rutor**: 0 = vila, 1 = «vickar» (en liten squash/stretch eller att något på saken rör sig, inom
samma yta), utom där annat står. Plus en ikon `ic_<id>` **12×12** till lastlistan.

| id | Sak | Storlek (w×h) | Form för fysiken | Beskrivning |
|---|---|---|---|---|
| `crate` | Låda | 16×16 | rektangel | Trälåda med spikade plank och ett ritat stämpelmärke (bara en symbol, ingen text) |
| `crate_long` | Långlåda | 28×12 | rektangel | Lång smal trälåda med rep runt |
| `barrel` | Tunna | 14×14 | **cirkel** (liggande tunna sedd från sidan = rund gavel) | Ektunna med järnband, sedd från gaveln så att den är rund och kan rulla |
| `goat` | Get | 22×18 | rektangel 22×14 nederst; huvud och horn får sticka upp i övre 4 px | Vit/ljusbrun get med skägg och små horn, står på fyra ben, **4 rutor**: 0 vila, 1 tuggar, 2 bräker (öppen mun), 3 blinkar |
| `piano` | Piano | 32×26 | rektangel | Svart pianino (sett framifrån): lock, vita och svarta tangenter, mässingspedaler, ljusstakar. Tungt |
| `cake` | Tårta | 18×14 | trapets: nederkant 18, överkant 10 | Tvåvåningstårta med rosa glasyr, vita prickar och ett körsbär, på ett tårtfat |
| `lens` | Fyrlins | 16×20 | åttahörning | Fyrens fresnellins: mässingsring upptill och nertill, glasringar som blänker gul-vitt, kantig/åttkantig silhuett |
| `plant` | Krukväxt | 12×22 | rektangel | Terrakottakruka med en hög yvig grön växt (fikus), lite topptung |
| `chair` | Stol | 16×20 | två delar: ryggstöd 4×20 längst till vänster + sits/ben 16×10 nederst | Vit pinnstol från sidan |
| `milkcan` | Mjölkkanna | 10×16 | rektangel | Blank mjölkflaska/mjölkkanna av plåt med lock |
| `haybale` | Höbal | 22×14 | rektangel (lite rundade hörn i bilden går bra) | Gul höbal med två snören |
| `clock` | Golvur | 10×30 | rektangel | Högt golvur i mörkt trä med urtavla och pendel (rutan 1: pendeln åt andra hållet) |
| `fishbox` | Fisklåda | 24×10 | rektangel | Låg blå plastback med is och fiskstjärtar som sticker upp (rutan 1: en fisk sprattlar) |
| `sack` | Postsäck | 16×12 | rektangel | Grå jutesäck med knut och en röd lapp utan text |
| `bathtub` | Badkar | 30×14 | rektangel | Vitt badkar på lejonfötter |
| `tuba` | Tuba | 18×20 | rektangel | Blank mässingstuba som ligger på sidan (glänser) |

### B3. Figurerna – `assets/chars/`

- **Hamnkapten Kajsa** – guiden: kraftig, glad hamnkapten med gul regnrock, blå skepparmössa, rödbrun fläta, stora
  stövlar och en visselpipa i snöre. Egen figur.
  - `kajsa` rutor **24×36**, fotpunkt nederkant mitten, `anims`: `idle` 4 (andas/blinkar), `wave` 4 (vinkar),
    `point` 2 (pekar åt höger), `cheer` 4 (armarna upp), `worry` 2 (händerna mot kinderna).
  - Porträtt 40×40 (bröstbild till pratbubblan): `kajsa_face_neutral`, `_happy`, `_wow`, `_worry`.
- **Öborna** på mottagarbryggan, 3 olika (`islander_a` fiskare med sydväst, `islander_b` dam med förkläde,
  `islander_c` barn med keps): rutor **14×22**, `anims`: `idle` 2, `cheer` 2 (hoppar med armarna upp), `sad` 2.
- `gull` 16×10 × 4 rutor (fiskmås som flyger) och `gull_sit` 12×10 × 2 rutor (sitter och tittar, blinkar).

### B4. Partiklar och små saker – `assets/fx/`

| Namn | Storlek | Beskrivning |
|---|---|---|
| `splash` | 28×22 × 6 rutor | Stort plask när något ramlar i (stänk upp, faller, ringar) |
| `splash_small` | 14×10 × 4 rutor | Litet plask |
| `ripple` | 20×5 × 4 rutor | Vattenring som breder ut sig |
| `buoy` | 14×14 × 2 rutor | Räddningsboj (röd/vit livboj) som guppar |
| `coin` | 8×8 × 4 rutor | Mynt som snurrar (guld, med ett ankare präglat) |
| `star_fly` | 14×14 × 4 rutor | Stjärna som snurrar (flyger till räknaren) |
| `sparkle` | 9×9 × 4 rutor | Glitter |
| `dust` | 8×8 × 4 rutor | Träflisa/dammpuff när något landar på däck |
| `note` | 8×8 | Musiknot (geten bräker, tubamusik) |
| `heart` | 8×8 | Hjärta |
| `bubble_bleat` | 12×10 | Liten pratbubbla med utropstecken-symbol (ingen text-bokstav: ett tjockt «!» går bra) |
| `confetti` | 4×4 × 6 rutor | Konfettibitar i palettens färger (rutorna = olika färger) |

---

## C. Gränssnittet – `tools/pix/c/`, `assets/manifest-c.json`

Menyerna ska se ut som saker ur en skärgårdshamn: **segelduk med rep i kanten, målade träskyltar, mässing och
nitar, sjökortspapper, fraktsedlar och signalflaggor**. Mjukt rundade hörn, tydligt och glatt, inte plottrigt.
Ingen likhet med andra spels menyer.

### C1. Typsnitt – `assets/ui/` (viktigast i C: all text i spelet ritas med dem)

Tre egna pixeltypsnitt, ritade av dig (inte kopierade), varierande teckenbredd:

| Namn | Versalhöjd | Användning |
|---|---|---|
| `font_small` | 5 px (x-höjd 4) | små etiketter och siffror |
| `font_med` | 7 px (x-höjd 5), radhöjd 10 | brödtext, knappar – ska vara mycket lättläst, lite rundad |
| `font_big` | 11 px (x-höjd 8), radhöjd 15 | rubriker – kraftig, glad «hamnskylt»-känsla, tjocka streck (2 px), gärna en antydan till sjömansstil |

Tecken (alla tre): `` !"#%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_abcdefghijklmnopqrstuvwxyz{|}~ÅÄÖåäöÉéÜü«»…–•×°★♥→←↑↓✓¤ `` (mellanslag först; `¤` ritas som ett litet mynt).
En PNG per typsnitt: alla tecken på en rad, **vit färg (#ffffff) på genomskinligt** (spelet färgar dem). Manifestet:
`"font_med": { "file": "ui/font_med.png", "h": 12, "base": 9, "cap": 7, "lh": 10, "space": 3, "glyphs": { "A": [x, w], … } }`
där `h` = remsans höjd, `base` = baslinjens y, `x`/`w` = tecknets läge och bredd i remsan (utan mellanrum; spelet
lägger 1 px mellan tecknen). Nedstaplar (g j p q y) får gå under baslinjen. Gör en provbild med en svensk och en
engelsk mening per typsnitt («Fyrvaktaren på Skarpö väntar på sin lins!», «Load the goat, mind the piano.») och
granska den noga.

### C2. Paneler och knappar – `assets/ui/` (9-slice: hörnen behålls, kanter och mitt dras ut)

| Namn | Storlek / slice | Beskrivning |
|---|---|---|
| `panel_sail` | 32×32 / 10 | Segelduk i kräm med sydd kant och ett tunt rep runt, liten skugga – den vanliga rutan |
| `panel_chart` | 32×32 / 10 | Sjökortspapper med tunn blå ram och hörnornament (butiken, sjökortslistor) |
| `panel_plank` | 32×32 / 8 | Målad träskylt av plank (rubrikskyltar), mörk trä-ram |
| `panel_navy` | 24×24 / 8 | Mörkblå emaljskylt med mässingsnitar i hörnen (översta raden, korta besked) |
| `panel_label` | 32×32 / 10 | Fraktsedel/lastlapp: kräm papper med en tjock röd rand upptill och hål för snöre (lastlistan, kvitton) |
| `bubble` | 24×24 / 8, `bubble_tail` 8×6 | Pratbubbla (kräm, mörk kontur) och pekspets (nedåt vänster) |
| `btn_red`, `btn_yellow`, `btn_blue`, `btn_cream`, `btn_green` + `_down` | 24×22 / 8 | Knappar som **målade, rundade brädor med en vit kantlinje** (som en livbåts skylt): ljus överkant och 4 px mörkare «tjocklek» nedtill som trycks in i `_down` (innehållet flyttas 2 px ner av spelet). Röd = huvudknapp (KASTA LOSS), gul = köp/belöning, blå = sjökort, kräm = vanlig, grön = klart/ok |
| `btn_round` + `_down` | 24×24 | Rund knapp som ett **mässingsinfattat skeppsfönster** (ljus mitt, där spelet ritar en 16×16-ikon med 4 px marginal) |
| `slot`, `slot_next` | 20×20 | Fack i lastlistan (kommande saker): litet sjökorts-/papplock; `_next` = nästa (gul kant) |
| `badge` | 12×12 | Liten rund bricka för antal |
| `dot` | 7×7 | Röd prick («något väntar») |
| `bar_bg`, `bar_fill`, `bar_fill_gold` | 9-slice 12×8 / 3 | Mätare: tomt rör, blå fyllning (vatten), guldfyllning (stjärnor/tid) |
| `clino` | 64×36 | **Krängningsmätaren** (balansmätaren): en halvcirkelformad skeppsinstrument-tavla i mässing med skala, grön sektor i mitten (±8°), gul utanför (±8–18°), röd längst ut (±18–30°). Mitten av halvcirkelns bas ligger på (32, 32). Visaren ritas av spelet |
| `card`, `card_today`, `card_taken`, `card_big` | 30×40 | Dagens belöning: sju kort som **fraktsedlar/paketlappar** med snöre. Vanligt, dagens (lyser, gul kant), taget (blekt med en stämpel-bock), dag 7 (guldkant, större stämpel) |
| `ribbon` | 9-slice 48×18 / 16 | Vimpel/banderoll (röd med vit kant) för «Framme!» |
| `tab`, `tab_sel` | 9-slice 24×18 / 8 | Flikar (signalflaggsfärger) |
| `hud_coin`, `hud_star` | 9-slice 24×14 / 6 | Små räknarbrickor överst (mynt resp. stjärnor), mörkblå med mässingskant |

### C3. Ikoner – `assets/icons/` (16×16 om inget annat sägs; tydliga silhuetter, mörk kontur)

`coin` · `star` · `star_empty` · `star_big` (24×24) · `star_big_empty` (24×24) · `rotate` (böjd pil) · `rotate_l` ·
`undo` · `drop` (nedåtpil mot låda = släpp) · `play` · `pause` · `close` · `back` · `gear` · `shop` (sjömanskista med
mynt) · `gift` · `calendar` · `streak` (en liten låga på en våg) · `friends` · `share` · `trophy` · `crown` · `lock` ·
`check` · `cross` · `music` · `sound` · `bell` · `globe` · `restore` · `heart` · `clock` · `info` · `more`
(kattansikte – «Fler spel») · `chart` (hoprullat sjökort) · `anchor` · `wrench` (varvet) · `deck` (bredare plank med
pilar ut) · `keel` (köl med vikt) · `rope` (hoprullad tross) · `buoy` (livboj) · `boat` (Tuffis i liten) · `storm`
(moln med blixt) · `mail` · `plus` · `arrow_l` · `arrow_r` · `home` · `snow` (frysskydd: iskristall) · `whistle`
(ångvissla) · `box` (låda)

Små varianter 10×10 för text i rad: `s_coin`, `s_star`, `s_lock`, `s_check`, `s_clock`, `s_streak`, `s_buoy`, `s_undo`, `s_box`.

### C4. Logotyp och appikon – `assets/logo/`

- `logo` ca 180×90: «TIPSY TUG» stort (egna bokstäver, kräm med mörkblå kontur, bokstäverna staplade lite snett
  som last som vickar, en liten bogserbåt eller en get på ett av bokstäverna) och «CARGO STACK» mindre under, på en
  röd banderoll eller träskylt. Genomskinlig bakgrund. Ska gå att läsa mot ljusblå himmel.
- `icon_1024.png` 1024×1024 **utan alfa** (ritad i 64×64 eller 128×128 och uppskalad med närmaste granne):
  röda Tuffis på blå vågor, **lutar lite**, med ett högt vickande torn av last på däck (låda, get överst, piano),
  gul kran-krok i övre kanten, solig himmel. Inga texter. Fyll hela ytan (iOS rundar hörnen).
- `icon_180.png` (samma, 180×180).

---

## Manifestformat (alla)

```json
{
  "sprites": {
    "tug_mid": { "file": "boats/tug_mid.png", "w": 8, "h": 40 },
    "smoke": { "file": "boats/smoke.png", "w": 10, "h": 10, "frames": 6, "fps": 8 },
    "kajsa": { "file": "chars/kajsa.png", "w": 24, "h": 36, "frames": 16,
      "anims": { "idle": [0, 4, 4], "wave": [4, 4, 6] } },
    "panel_sail": { "file": "ui/panel_sail.png", "w": 32, "h": 32, "slice": 10 }
  },
  "fonts": { "font_med": { … } }
}
```
`anims`: namn → [första rutan, antal, bilder per sekund]. `w` är alltid EN rutas bredd. Namnen i `sprites` ska vara
exakt de som står i den här specen (spelkoden slår upp dem). Mönstrade paneler som ska kaklas i stället för dras ut
får `"tile": true`.

## Leverans

1. Alla filer + manifest + `build.py` som gör om allt (`python tools/pix/<x>/build.py`).
2. Översiktsbilder i `assets/_preview/` (och GIF:ar för animationerna).
3. En kort rapport: vad som gjordes, vad som avviker från specen (namn, storlekar) och vad du är minst nöjd med.
