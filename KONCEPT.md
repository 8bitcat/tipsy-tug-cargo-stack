# Tipsy Tug: Cargo Stack

*Fysikpussel (stapla och balansera)* · koncept k-202612132002-4 från Studions konceptfabrik, släppt i produktion av Carl 2026-12-13 23:42:00

> Lasta en liten bogserbåt så högt det går med skumpiga lådor, getter och pianon, och få allt hela vägen till nästa hamn utan att tappa något.

Skärgårdsbåten Tuffis är öarnas enda förbindelse, och alla vill skicka något: pianon, getter, tårtor och fyrlinser. Du är lastmästaren som staplar på däck och styr genom vågorna. Ju mer som kommer fram, desto mer betalar öborna.

## Så spelas det
- Välj nästa ö på sjökortet och se lastlistan
- Lasten kommer en sak i taget på kranen: vrid och släpp
- Båten krängar efter tyngdpunkten, och en mätare visar balansen
- Tryck på Kasta loss: vågorna gungar båten i 15 sekunder
- Det som ramlar i sjön dras från lönen
- I hamnen räknas lasten, och du får mynt och stjärnor
- Uppgradera båten med bredare däck, rep och barlast

## Kärnloop
- Ta en sak från kranen och vrid den
- Släpp den på däck och se båten kränga
- Kasta loss och rid ut vågorna
- Räkna lasten i hamnen och uppgradera båten

## Huvudskärmen (skiss)
```
 TIPSY TUG   ö 7/30   ¤ 1240
      [kran]=====+
                 |
             [PIANO]
   balans  <---|--->
          [GET]
       [LÅDA][TÅRTA]
      [LÅDA][LÅDA]
    |____TUFFIS______|
 ~~~~~~~~~~~~~~~~~~~~~~~~~~~
  ~~~  ~~~   ~~~   ~~~  ~~~
 Kvar: lins, stol, kruka
 [Vrid] [KASTA LOSS] [Ångra]
```

## Progression
Sjökortet visar 30 öar i tre skärgårdar. Varje ö kräver mer och knöligare last, och varvet visar nästa båtdel och vad den kostar, så att spelaren alltid ser vad lönen ska räcka till.

## Skäl att komma tillbaka
- Dagens last är samma lastlista för alla, med topplista bland vänner
- Varvet bygger klart uppgraderingen över natten
- Veckans stormevent ger extra hög lön

## Notiser
- Lokal: Fyrvaktaren på Skarpö väntar på sin lins, dagens last är klar
- Lokal: Varvet har byggt klart ditt nya däck
- Server: Maja fick 14 saker hela vägen fram på dagens tur. Slå henne!

## Så får vi folk att betala
Alla öar går att klara gratis. Köpen ger båtdelar snabbare, ångra-drag och nya båtar. Spelaren betalar efter en tur där pianot nästan kom fram.

- Räddningsboj (19 kr): 10 ångra-drag och 5 räddningsbojar som fångar en sak som ramlar i – erbjuds: Från ö 5, i hamnrutan efter en tur där något ramlade i
- Varvspaketet (49 kr): Bredare däck, köl med barlast och 3000 mynt – erbjuds: Startpaket från session 3, gäller i 72 timmar
- Kaptensflottan (89 kr): Tre nya båtar med egna egenskaper (pråm, katamaran, ångbåt) och dubbla mynt för alltid – erbjuds: I butiken och när den andra skärgården låses upp

Första erbjudandet: Räddningsbojen visas tidigast vid ö 5, efter en tur där last ramlade i.. Allt går att klara gratis med skicklighet. Köpen ger hjälp och nya båtar, och spelet har inga annonser och ingen spårning.

## Stil
Pixelgrafik från sidan: en liten röd bogserbåt med skorsten på ett gungande blått hav och en gul hamnkran. Lasten är lustig och vickar lite: lådor, getter, pianon, tårtor, fyrlinser och krukväxter. I bakgrunden syns öar med vita stugor och klippor, och måsar flyger förbi.

Palett: #16243a, #3a7bb8, #f4ecd6, #d8432f, #f5c242

## Ljud
Glad dragspels- och tubamusik (ACE-Step). Träklonk och gnissel när saker landar, plask när något ramlar i, getbräk och ångvissla (Stable Audio).

## Motor
Ny lätt 2D-fysik i canvas (Matter.js, MIT-licens). Butik, uppgraderingar, notiser och statistik från Pixel Pizza-motorn

## Konkurrensen i App Store (App Store-data)
- Going Balls (SUPERSONIC STUDIOS LTD): 432028 betyg, 4.6★, Free
- Stack Jump (Voodoo): 298743 betyg, 4.6★, Free
- Cut the Rope: Physics Puzzle (ZeptoLab UK Limited): 289184 betyg, 4.8★, Free
- TENKYU (keepgamesimple LLC.): 255298 betyg, 4.6★, Free
- Royal Smash! - Physics Puzzle (CYPHER GAMES YAZILIM PAZARLAMA ANONIM SIRKETI): 208266 betyg, 4.7★, Free

## Risker
- Fysiken måste vara stabil och rättvis på alla iPhone-modeller, annars känns förluster orättvisa
- Fysiken kan bete sig olika på olika enheter, vilket gör dagens topplista svår. Använd fast tidssteg och fast slumpfrö
- Genren har många enkla gratisappar, så båtresan och lasten måste få spelet att sticka ut

## Varför
Att stapla och balansera förstås direkt och är roligt att se gå fel, vilket ger ögonblick att dela. Vågfasen gör det till mer än ett vanligt staplingsspel, och genren är ny för oss.

Konceptsidan med bilder: https://claude.ai/artifact/F9g5W1MSthUvKL1q7BTMKr
