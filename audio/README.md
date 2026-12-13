# Ljud och musik – Tipsy Tug: Cargo Stack

Allt ljud görs med lokal AI på grafikkortet (inga köpta eller nedladdade ljud, ingen molntjänst):
ljudeffekterna med Stable Audio Open 1.0 och musiken med ACE-Step. Skripten ligger i `D:\GamesProjects\ai-ljud\`
(kopior av Greenhouse Grid Logics kedja, prefix `tt`).

Stämning: glad skärgård, en liten röd bogserbåt som lastas med lådor, getter, pianon och tårtor. Glad dragspels- och
tubamusik, träklonk och gnissel när saker landar, plask när något ramlar i, getbräk och ångvissla. Inga röster eller
sång i musiken. Allt ska vara mjukt och trevligt att höra många gånger.

## Filerna som skapas

`audio\sfx\` (m4a/AAC, mono, toppnivå −1 dB, 3 tagningar per ljud och den bästa väljs på mått). Filnamnet är nyckeln
som spelet spelar ljudet med:

| Fil | Vad |
|---|---|
| `klick.m4a` | kort mjukt träknack för knappar |
| `oppna.m4a` / `stang.m4a` | segelduk/papper som vecklas ut / kort duk- eller träklapp |
| `fel.m4a` | dovt, vänligt träbonk |
| `kop.m4a` | köp: mynt i en plåtburk + liten klocka |
| `gava.m4a` | kort glad fanfar på dragspel och klockspel (~2 s) |
| `stjarna.m4a` | en stjärna: liten klar klocka |
| `kran.m4a` | kranen: elektrisk vinsch/kedja som surrar (~1 s) |
| `slapp.m4a` | krokens lås klickar upp, litet metallklonk |
| `landa_tra.m4a` | trälåda landar på trädäcket: kraftigt träklonk |
| `landa_mjuk.m4a` | mjuk duns: säck eller hö landar |
| `landa_tung.m4a` | tungt klonk med lite pianoklang (pianot landar) |
| `gnissel.m4a` | trä som knarrar när båten krängar (1–2 s) |
| `plask.m4a` | stort plask när något faller i havet |
| `plask_litet.m4a` | litet plask |
| `get.m4a` | getbräk, kort och komiskt |
| `vissla.m4a` | ångvissla från en liten båt (~2 s) |
| `vag.m4a` | en våg skvalpar mot skrovet |
| `boj.m4a` | gummibojen fångar något: gummigny + litet plask |
| `framme.m4a` | glad ankomstjingel på dragspel och tuba (~3 s) |
| `mynt.m4a` | mynt räknas, tickande klink |
| `synd.m4a` | kort snäll «synd»-ton på tuba |
| `varv.m4a` | hammarslag och spärrhake på varvet (~2 s) |
| `mas.m4a` | fiskmås som skriar avlägset |
| `klocka.m4a` | skeppsklocka, ett ding |
| `aska.m4a` | avlägset åskmuller (~3 s) |
| `hamn.m4a` | **slinga**, 20 s sömlös hamnatmosfär: skvalp mot kajen, måsar, knarrande trossar (spela med `loop`) |
| `hav.m4a` | **slinga**, 20 s sömlös: till sjöss, vågor och en mjuk dunkande båtmotor (spela med `loop`) |

`audio\music\` (m4a/AAC 112 kbit/s stereo, klippta så att de kan slingas, 2 tagningar per låt och den bästa väljs):

| Fil | Vad |
|---|---|
| `meny.m4a` | glad skärgårdsvals på dragspel och tuba, lite mandolin, morgonstämning, ~88 bpm, ~60–100 s |
| `lasta.m4a` | lugn, lätt och lite busig lastningsmusik: dragspel + pizzicato + lätt tuba, ~96 bpm, ~75–130 s |
| `resa.m4a` | studsande polka på tuba och dragspel med lätt trumma/tvättbräda, ~116 bpm, ~75–130 s |

Längden på musiken beror på var den bästa sömmen hittas (slingan slutar någonstans i låtens sista 45 %).

## Kedjan

| Fil i `ai-ljud\` | Gör |
|---|---|
| `gen_tt_musik.py` | ACE-Step, 3 låtar × 2 → `ut-tt\musik\<namn>_<1\|2>.wav` (promptarna står här) |
| `gen_tt_sfx.py` | Stable Audio, 28 ljud × 3 → `ut-tt\sfx\raw\<namn>_<1..3>.wav` (promptarna står här) |
| `tt_valj.py` | trimmar, väljer, slingar och kodar till den här mappen (ingen GPU) |
| `tt_kedja.sh` | hela kedjan: musik → ljud → `tt_valj.py auto` → `tt_valj.py kontroll` → «KLART» |
| `tt_start.cmd` | startar kedjan fristående genom jobbsystemet (`jobb.mjs kor`) |

Jobbet står i kön till grafikkortet (`D:\GamesProjects\_lock\KO.md`, raden «Tipsy-ljud», jobb `job-000031`, rad 28),
ställt 14 dec 2026. Startas fristående med `tt_start.cmd job-000031`: den väntar på sin tur utan att ha någon modell i
minnet, kör allt själv och tar bort raden ur kön när den är klar.

## Se läget

```bash
tail -20 D:/GamesProjects/ai-ljud/ut-tt-kedja.log                       # huvudloggen: «väntar», «start», «klar», «KLART»
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs visa job-000031    # jobbets status och historik i kön
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs lista --ko gpu     # hela kön
```

Övriga loggar i `ai-ljud\`: `ut-tt-musik-meny.log`, `ut-tt-musik-lasta.log`, `ut-tt-musik-resa.log`, `ut-tt-sfx.log`,
`ut-tt-valj.log` (val och kodning), `ut-tt-kontroll.log` (längd och ljudstyrka per fil).
Klart = sista raden i `ut-tt-kedja.log` är «KLART» och `ut-tt-kontroll.log` slutar med `SAKNAS: inget | varningar: 0`.
Står det «SLUT MED FEL: …» har ett steg misslyckats (raden lämnar ändå kön, så att den inte spärrar för andra).

## Köra om val och kodning (utan grafikkort, när som helst)

```bash
cd /d/GamesProjects/ai-ljud
venv-ace/Scripts/python.exe tt_valj.py auto                  # allt: analys, bästa tagningen kodas, bästa låten slingas
venv-ace/Scripts/python.exe tt_valj.py kontroll              # längd och ljudstyrka för filerna i den här mappen
venv-ace/Scripts/python.exe tt_valj.py koda fel=2 plask=3    # välj en annan tagning för enstaka ljud (efter `analys`)
venv-ace/Scripts/python.exe tt_valj.py musik meny=1@8        # annan låttagning; @8 = slingan börjar 8 s in
```

`auto` väljer bara på mått (ingen har lyssnat). Lyssna gärna på tagningarna i `ai-ljud\ut-tt\sfx\proc\` och
`ut-tt\musik\`, och titta på spektrogrammen `ut-tt\sfx\ark_*.png`. Valen sparas i `ut-tt\val.json`.

## Göra om ljud (kräver grafikkortet, ställ dig i kön först)

```bash
node D:/GamesProjects/kontrolltorn/app/jobb/jobb.mjs ny --ko gpu --session "<session>" --jobb "Tipsy-ljud: omtagning …" --tid "~10 min"
# hela kedjan igen (färdiga filer hoppas över), fristående:
powershell -NoProfile -Command "Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c D:\GamesProjects\ai-ljud\tt_start.cmd <job-id>'}"
# eller enstaka ljud med nya frön (varianterna 4–6), när raden står först:
cd /d/GamesProjects/ai-ljud
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv/Scripts/python.exe gen_tt_sfx.py get plask --fran 4
SANTA_LAS_I_SKRIPTET=1 venv/Scripts/python.exe santa_kor.py venv-ace/Scripts/python.exe gen_tt_musik.py meny --fro 3
```

Torrkörning utan modell: `bash /d/GamesProjects/ai-ljud/tt_kedja.sh --torr`.

Licenser: Stable Audio Open 1.0 (Stability AI Community License, fritt kommersiellt bruk under 1 MUSD i årsintäkter)
och ACE-Step (Apache 2.0). Ljuden är våra egna.
