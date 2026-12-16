# Vánoční kvízová hra

Grafická hra v Pythonu s oknem vytvořeným pomocí `tkinter`. Po zadání jména postupně dostane hráč 15 náhodně zamíchaných otázek a za každou správnou odpověď získá jeden dárek.

Po skončení kvízu může hráč klikatelně utratit dárky v vánočním obchodě za předem nastavené odměny.

## Spuštění

```bash
python3 main.py
```

Odpovědi vybírej kliknutím na tlačítko `A`, `B` nebo `C`.

Po skončení výběru odměn se zobrazí moderní uživatelský profil s výsledkem jména, počtu správných a špatných odpovědí, procentuální úspěšností a vybranými odměnami.

Na webové obrazovce létají kolem kvízového boxu barevné ozdoby, perníky a klikatelný dárek. Označuje se pouze dárek; ozdoby a perníky jsou dekorativní a nic do hry nepřidávají.

Pozadí obsahuje větší množství různě natočených ozdob, perníků, sněhových vloček, zvonků, stromečků, hvězd a cukrovinek, které se jemně pohupují. Dárky se zobrazují méně často a lze si jich najednou sebrat nejvýše několik. Otázky jsou orámované vánočním rámečkem.

Hlavní box je zvětšený a stojí ve vnější vánočním rámu. Webové pozadí obsahuje sníh, svítící měsíc, zasněžené kopce a stromy.

Po kliknutí na dárek se nad místem sebrání krátce zobrazí `+1`. Ve všech třech odpovědích se po kliknutí objeví symbol v pravém rohu: zelená fajfka u správné odpovědi a červený křížek u špatných odpovědí. Po poslední otázce se všechny létající dárky odstraní a již se nově nezobrazí.

Na každou otázku je limit 10 sekund. Po zvolené odpovědi hra automaticky pokračuje po 1 sekundě. Pokud čas vyprší, odpověď se započítá jako špatná a hra také automaticky pokračuje po 1 sekundě.

Sníh se skládá z náhodně rozmístěných částic různých velikostí, výšek a rychlostí. Finální profil uvádí celkový čas, který hráč potřeboval k dokončení kvízu.

Otázky lze kdykoli přeskočit tlačítkem „Přeskočit otázku“, i před odpovědí. Profil uvádí, kolik dárek hráč sebral v pozadí. Odemčené odměny se zobrazí jako animovaný seznam s vlastním obrázkem.

Po zadání jména lze vybrat obtížnost: Lehká (15 sekund a 2× dárky), Střední (10 sekund a 1× dárky) nebo Těžká (5 sekund a 0.5× dárky).

Po dokončení otázek se obchod s odměnami postupně rozbalí a poděkuje hráči za hraní. Přechod na finální profil má stejné odstupňované reveal animace.

Na počítači s grafickým prostředím se otevře desktopové okno `tkinter`. Pokud hra běží ve vzdáleném prostředí bez displeje, automaticky se spustí webová verze na adrese `http://127.0.0.1:8000`. V Codespaces použij port 8000 z panelu portů.

## Testy

```bash
python3 -m unittest -v
```