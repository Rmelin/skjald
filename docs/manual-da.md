# Skjald · Brugervejledning

Tryk `V` i overblikket for at åbne vejledningen. Søg med `/`, vælg et kapitel med piletasterne og tryk `Enter`. `Esc` går tilbage. I selve programmet viser `?` genvejene til den aktuelle visning.

## Kom i gang

Har du allerede en Hugo-hjemmeside? Find mappen med Hugo-konfigurationen og `content/`. Skjald bruger dine eksisterende mapper.

1. Start `skjald`. Tryk `Ctrl+L` for dansk. Skriv et navn, fx Rejser, og tryk `Tab`.
2. Skriv stien til Hugo-mappen, fx `~/sites/rejser`. Tryk `Enter` for at finde indholdsmapper. Tjek sproget, hvis du har flere.
3. Vælg mappen med artikler, fx `content/da/blog`. Lad Mikroindlæg stå tomt, hvis du ikke bruger dem. Angiv fx `Europe/Copenhagen` som tidszone.
4. Tryk `Enter` uden for feltet Hugo-mappe. Gennemgå stierne, og tryk `y` for at gemme. `Esc` går tilbage.

Du kan nu vælge et indlæg med piletasterne og læse det med `Enter`. Opsætningen ændrer ingen indlæg og udgiver intet.

## Installation og opdatering

Kør `uname -s` og `uname -m` i terminalen. Vælg arkivet til Apple Silicon på macOS 15+ eller Ubuntu 24.04 på ARM64 eller x86-64. Hent også `SHA256SUMS` fra samme udgivelse.

Kontrollér arkivet før udpakning. På macOS bruger du `shasum -a 256 FILNAVN`, på Linux `sha256sum FILNAVN`. Sammenlign hele resultatets kontrolsum med linjen for netop dit arkiv. Stop ved forskelle.

Pak ud i en ny mappe, og kør `./skjald --version` derfra. Binærfilerne er usignerede. Følg din computers sikkerhedspolitik. Brug `./skjald` i stedet for `skjald`, hvis programmet ikke ligger i din PATH.

Hugo bruges til lokal visning og byg. Billedvisning kræver ImageMagick 7 (`magick`). Git viser status. Behold den tidligere programfil, indtil den nye er afprøvet.

## Hjemmesider, sprog og udseende

`A` tilføjer en hjemmeside. `E` åbner indstillinger for den aktive hjemmeside. Brug `Tab` mellem felter, `←` og `→` til valg, `Ctrl+U` til at rydde et tekstfelt og `PgUp` eller `PgDn` mellem afsnit.

`s` åbner listen. Vælg med `Enter`. `B` viser antal indlæg, kladder, advarsler og Git-status på tværs af hjemmesider.

Under Indstillinger skifter `Enter` tema, ikoner eller sprog. Slå ikoner fra, hvis du ser firkanter. `Ctrl+L` skifter mellem dansk og engelsk. Afslut normalt med `q` for at gemme valget.

I terminalen gemmer `skjald language da` og `skjald language en` straks. Sproget gælder alle hjemmesider i samme opsætning.

## Skriv og redigér et indlæg

1. Tryk `n` for en artikel eller `m` for et mikroindlæg, hvis feltet er aktiveret.
2. Skriv titel eller tekst. Brug `Tab` til næste felt. Adskil tags og kategorier med komma. Vælg et kategoriforslag med piletasterne og `Tab`, eller behold din tekst med `→`.
3. Angiv eventuelt en lokal billedsti uden anførselstegn. Tryk `Enter` for at gennemgå kladden.
4. Tryk `Enter` for at gemme eller `e` for at gemme og åbne editoren. Skriv brødteksten i editoren.

På et eksisterende indlæg åbner `e` selve filen. `a` åbner metadata som titel, slug, forfatter og kladdestatus. `Enter` viser forskellen, `y` gemmer. Slår du kladdestatus fra, kan indlægget komme med i næste byg.

## Find, læs og markér favoritter

Tryk `/` i overblikket for at søge i alle indlæg. Prøv `category:"Åbent hus" status:draft` eller `tag:rejser date:2026-03`. Søgeord som `author:`, `date:` og `status:` er ens på begge sprog. `Enter` beholder filteret. `Esc` rydder det.

`o` skifter mellem senest redigeret og datoen i indlægget. `*` markerer en favorit, `z` viser kun favoritter. Tryk igen for at vende tilbage. `r` genindlæser filer fra disken.

`Space` viser eller skjuler forhåndsvisning. Tryk `PgDn` for at læse hele indlægget. Rul med `j` og `k`, skift side med `PgUp` og `PgDn`, og brug `Tab` til filoplysninger. `O` viser filen i filhåndteringen.

## Kategorier og tags

Åbn Kategorier med `c` eller Tags med `K`. Vælg fx Uden kategori. Tryk `Tab` for at gå til indlæggene. `Space` markerer ét indlæg, `A` markerer alle viste, og `0` rydder valget. Markeringer følger med mellem filtre.

`a` tilføjer, `n` opretter, `r` fjerner, og `p` erstatter listen. Vælg navne med `Space`. Tryk `Enter`, gennemgå ændringerne og godkend med `y`. `m` omdøber eller sammenlægger på hele hjemmesiden, også uden for markeringen.

Prøv `s` for lokale forslag eller `q` for hurtig tildeling til indlæg uden kategori. Vælg et tal, `→` for at springe over eller `←` for at gå tilbage. `Enter` samler valgene til gennemgang. `P` udvider forhåndsvisningen.

`H` viser mulige dubletter. `T` viser fordelingen pr. år. I Tags flytter `v` valgte tags til kategorier og fjerner dem fra taglisten.

## Obsidian og Markdown

Tryk `E`. Vælg `obsidian` eller `markdown` under Kilde. Angiv notemappen og eventuelt en separat mediemappe. Hold noter adskilt fra Hugos indholdsmappe. Nye kladder fra `n` oprettes fortsat i Hugo.

Tryk `i` fra overblikket. Vælg en note og tryk `Enter`. Kontrollér filnavne, tekst og billeder. Lille `y` importerer en ny note som kladde.

Hvis begge filer findes, skal du vælge retning. Standardvalget erstatter Hugo-indlægget med en kladde, også hvis det var udgivet. `r` erstatter noten med Markdown fra Hugo. `l` beholder begge filer og registrerer dem som nyt sammenligningsgrundlag.

Kontrollér retningen før du bekræfter med stort `Y`. Ved konflikt kan du afbryde med `Esc`, flette manuelt og derefter gennemgå begge filer igen.

## Kopiér kun kategorier til noter

Eksempel: Hugo har kategorierne Python og Software. Noten har kun Python. Du vil tilføje Software uden at ændre notens tekst.

1. Tryk `c`, gå til indlægget med `Tab`, og markér det med `Space`.
2. Tryk `b`, vælg Software med `Space`, og tryk `Enter`.
3. Kontrollér at forskellen kun viser den ønskede ændring i noten. Tryk `y` for at gemme.

Under `E` → `PgUp` → Kategorisynk. vælger du, om fremtidige kategoriændringer skal spørge hver gang, gemmes begge steder eller kun i Hugo. Ved spørgsmål vælger `b` begge og `h` kun Hugo.

Begge filer skal kunne knyttes entydigt til hinanden via en note og Hugos `index.md`. Ved afbrydelse skal du kontrollere begge filer og historikken. Hver fil gemmes separat.

## Billeder og karantæne

`M` åbner mediebiblioteket. Søg med `/`, vis billedet med `Space`, og forstør med `Enter`. `I` analyserer billeder. Delte kopier i Hugo og Obsidian kan være nødvendige for synkronisering.

Ingen reference betyder, at Skjald ikke fandt en henvisning. Et tema eller en ekstern side kan stadig bruge filen. Kontrollér stien manuelt.

1. Vælg en egnet Hugo-fil, tryk `x`, skriv `MOVE`, og tryk `Enter`.
2. Kontrollér hjemmesiden lokalt med `v`. `Q` åbner karantænen. Brug `r`, skriv `RESTORE`, og tryk `Enter` for at gendanne.
3. Karantæne optager stadig plads. Efter kontrol af sikkerhedskopien kan du slette én fil permanent med `D`, `DELETE` og `Enter`. Det kan ikke fortrydes.

## Kalender, planlægning og statistik

`C` åbner kalenderen. Piletasterne skifter dag eller uge. `[` og `]` skifter måned. `t` går til i dag. `Tab` skifter mellem dagens begivenheder.

Vælg en kladde med `D` fra kalenderen. På et valgt indlæg åbner `S` planlægning. Angiv et fremtidigt lokalt tidspunkt som `2030-05-01 09:00`. Kontrollér tidszonen. Gennemgå med `Enter`, og gem med `y`. Det sætter `draft: false`.

`U` annullerer og gør indlægget til en kladde. `X` angiver udløb. `R` fjerner udløb og kan gøre indlægget synligt igen.

`T` viser statistik baseret på lokale datoer. Skift år med `[` og `]`. Skjald starter ikke automatisk et byg. Du skal selv bygge og udgive ved udgivelse og udløb.

## Advarsler, sikkerhedskopier og fortrydelse

Åbn Advarsler med `W`. Vælg et indlæg og tryk `f`. Læs de fjernede og tilføjede linjer. `y` godkender, `Esc` afbryder. Stort `F` gennemgår alle automatiske rettelser, også uden for et søgefilter.

I Advarsler viser `L` historik og stier til sikkerhedskopier. `u` viser, hvordan seneste handling kan fortrydes. Kontrollér først, hvad der er med i ændringen. `y` bekræfter. Er filerne ændret siden, stopper handlingen.

Skjald gemmer sikkerhedskopier i `backups/` under konfigurationsmappen. Direkte redigering med `e` er uden for denne historik.

På et indlæg i overblikket flytter `x` efter gennemgang, `TRASH` og `Enter` til systemets papirkurv. En hel indlægsmappe kan være med. Gendan fra papirkurven. En separat note berøres ikke.

## Lokal visning og udgivelse

Tryk lille `v` for at se hjemmesiden med kladder. Åbn adressen, som Hugo viser, og stop visningen med `Enter`. `b` bygger lokalt uden kladder, fremtidige eller udløbne indlæg.

Kontrollér Git-gren, mål og udgivelsesmetode under `E`. Start med `d` og `Enter` for en prøvekørsel. En rsync-prøvekørsel kan oprette en SSH-forbindelse.

`p` åbner gennemgangen af en udgivelse. Kontrollér filerne og eventuelle sletninger på serveren. Git kan medtage kladder og billeder, selv om Hugo udelader dem fra hjemmesiden. Et push kan også dele tidligere commits.

Hvis hjemmesiden hedder Rejser, godkender du Git med `git Rejser` og udrulning med `deploy Rejser`. Kun planlagte trin kræver svar. Tryk `Enter` uden tekst ved et af spørgsmålene for at annullere begge trin, før noget sendes. `H` viser historikken.

Hvis en kladde mangler på den byggede side, så tjek kladdestatus, udgivelsesdato, udløb og tidszone med `Tab` i læsevisningen.

## Genveje på én side

- `V` vejledning · `?` hjælp · `Ctrl+P` kommandoer · `Ctrl+L` sprog
- `↑↓` flyt · `→` åbn · `←` tilbage · `Esc` afbryd · `q` afslut
- `n` artikel · `m` mikroindlæg · `e` editor · `a` metadata
- `/` søg · `o` sortering · `*` favorit · `z` favoritter · `r` genindlæs
- `Space` vis · `PgDn` læs · `O` mappe · `x` gennemgå flytning
- `c` kategorier · `K` tags · `i` noter · `M` medier
- `I` billedanalyse · `Q` karantæne · `W` advarsler
- `C` kalender · `T` statistik · `S` planlæg · `X` udløb
- `s` skift hjemmeside · `B` alle · `A` tilføj · `E` redigér
- `v` lokal visning · `b` byg · `d` prøvekør · `p` udgiv · `H` historik

Genvejene gælder i overblikket. I andre visninger kan samme tast have en anden funktion. Se nederste linje eller tryk `?`.

## Kommandoer i terminalen

Kør kommandoerne fra din terminal. `skjald --help` viser alle muligheder. Her er eksempler, som du kan bruge uden at ændre indlæg:

```sh
skjald --version
skjald site list
skjald status
skjald doctor
skjald list --drafts
skjald search 'category:"Åbent hus"'
skjald source list
skjald schedule list
skjald stats 2026
skjald warnings
skjald history
```

Vil du oprette en kladde, så kontrollér først den aktive hjemmeside med `skjald status`. Kør derefter fx `skjald new "Min første tur" --categories Rejser --edit`.

## Spørgsmål og fejlfinding

**Hvor er menuen?** Under 66 kolonner eller 13 rækker skjules sidepanelet. Tryk `h` og derefter `j` eller `k` for at skifte afsnit. Mindste størrelse er 32 × 8.

**Hvor er mine indlæg?** Ryd søgningen med `Esc`, slå favoritfilteret fra med `z`, hvis det er aktivt, og tryk `r`. Tjek den aktive hjemmeside og artikelmappe med `E`. Er mappen flyttet, kan du starte med `skjald setup`.

**Hvorfor ser jeg ingen billeder?** Kontrollér `magick -version` og den lokale filsti. Gør vinduet højere. Prøv `SKJALD_GRAPHICS=cells skjald` ved problemer med terminalens grafik.

**Hvor ligger indstillingerne?** Som standard i `~/.config/skjald`. `SKJALD_HOME` kan pege på en anden absolut sti. Hold mappen privat og adskilt fra Hugo og dine noter.

## Skærmbilleder

![Overblik med indlæg og forhåndsvisning](dashboard.svg)

[Læsevisning](reader.svg) · [Kalender](calendar.svg) · [Statistik](statistics.svg) · [Kort rundvisning](tour.gif)

[Installation og kildekode](install.md) · [Detaljeret opslagsværk](guide.md) · [English](manual-en.md)
