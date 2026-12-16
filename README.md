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

Po kliknutí na dárek se nad místem sebrání krátce zobrazí `+1`. Vedle zodpovězené otázky se zobrazí zelená fajfka nebo červený křížek v kolečku. Po poslední otázce se všechny létající dárky odstraní a již se nově nezobrazí.

Na počítači s grafickým prostředím se otevře desktopové okno `tkinter`. Pokud hra běží ve vzdáleném prostředí bez displeje, automaticky se spustí webová verze na adrese `http://127.0.0.1:8000`. V Codespaces použij port 8000 z panelu portů.

## Testy

```bash
python3 -m unittest -v
```