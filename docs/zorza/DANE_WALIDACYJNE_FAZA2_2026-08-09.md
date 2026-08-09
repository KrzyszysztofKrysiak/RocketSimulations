# DANE WALIDACYJNE FAZY 2 — research literaturowy (2026-08-09)


## Whitmore-Chandler blowdown (pewnosc: wysoka)

DWA KOMPLETNE ZESTAWY DO TESTU REPRODUKCJI BLOWDOWN (oba z otwartych PDF, liczby zweryfikowane w 2 niezaleznych zrodlach).

=== ZESTAW A (GLOWNY): Zilliac & Karabeyoglu AIAA 2005-3549, TEST 1 (N2O, goracy odpal — wyplyw do komory spalania) ===

WARUNKI POCZATKOWE I GEOMETRIA (zrodlo: Fernandez 2009, rozdz. 4-1 i Tabela 4.1, str. 20-21 pracy; wartosci wg autorki uzgodnione osobiscie z Zilliakiem — to RZECZYWISTE masy zaladunku, nie przyblizone z macierzy testow):
- Zbiornik: aluminium 6061-T6, masa zbiornika 6.4882 kg, objetosc wewnetrzna V = 0.0354 m3
- Geometria zbiornika (Zimmerman AIAA 2013-4045, Tabela 2): dlugosc 1.652 m, srednica wewn. 19.05 cm, scianka 3.18 mm
- Calkowite pole wtryskiwacza A_inj = 1.219352e-4 m2 (121.94 mm2)
- TEST 1: Ti = 286.5 K, m_zaladowana = 19.32933 kg, CD = 0.425 (CdA = 5.182e-5 m2), czyste N2O (bez helu)
- Cisnienie wsteczne = cisnienie komory, wielomian [Pa]: Pe(t) = -2924.42 t^6 + 46778.07 t^5 - 285170.63 t^4 + 813545.02 t^3 - 1050701.53 t^2 + 400465.85 t + 1175466.2 (fit z pominieciem transjentu startowego; eksperymentalnie Pc ~1.0-1.15 MPa przez wiekszosc biegu)
- Niezalezne potwierdzenie (Zimmerman 2013, Tabela 3): napelnienie 64%, Pi = 4.502 MPa, Ti = 286.5 K, mi ~20.0 kg (zaokraglone), t_LRO = 4.91 s (koniec fazy cieklej)
- UWAGA: Zimmerman Tabela 4 podaje CdA DOPASOWANE do modeli przy ich zalozeniach (EQ 86.6 mm2, CP 107, ZK 93.5) — to NIE jest fizyczne CdA; fizyczne = 0.425 x 121.94 mm2 z cisnieniem wstecznym Pe(t)
- Temperatury W ZBIORNIKU NIE MIERZONO (Fernandez str. 21: Ti przyjete rowne temperaturze otoczenia) — brak eksperymentalnego T(t) dla tego testu; celem reprodukcji jest p(t) i m(t)

p(t) EKSPERYMENT TEST 1 [MPa] (digitalizacja ze SCIEZEK WEKTOROWYCH fig. 9 Zimmerman 2013-4045 — nie odczyt pikselowy; blad ~+-1%; potwierdzone kroswalidacja z fig. 4.2.1a Fernandez, zgodnosc <1%):
t=0.00: 4.50 (plaski odcinek startowy; Pi=4.502) | t=0.25: 4.23 | t=0.50: 3.96 | t=0.75: 3.78 | t=1.00: 3.58 | t=1.25: 3.44 | t=1.50: 3.37 (lokalne minimum — dip) | t=1.75: 3.47 | t=2.00: 3.52 (lokalne maksimum — odbicie) | t=2.25: 3.48 | t=2.50: 3.44 | t=2.75: 3.36 | t=3.00: 3.33 | t=3.25: 3.26 | t=3.50: 3.22 | t=3.75: 3.15 | t=4.00: 3.13 | t=4.25: 3.04 | t=4.50: 2.98 | t=4.75: 2.89 | t=5.00: 2.75 (tuz po LRO 4.91 s — zalamanie) | t=5.25: 2.49 | t=5.50: 2.24 | (Fernandez do t=6.0: 1.80)

m(t) EKSPERYMENT TEST 1 — calkowita masa N2O w zbiorniku (digitalizacja wektorowa fig. 4.2.1b Fernandez; oryginal w kmol, przeliczenie x44.013 kg/kmol; blad ~+-1-2%):
t=0.0: 19.4 kg (0.4414 kmol; zgodne z 19.33 kg zaladowanej) | t=0.5: 18.3 | t=1.0: 16.3 | t=1.5: 14.8 | t=2.0: 13.2 | t=2.5: 11.5 | t=3.0: 9.9 | t=3.5: 8.3 | t=4.0: 6.8 | t=4.5: 5.2 | t=5.0: 3.8 | t=5.5: 2.8 | t=6.0: 2.2 kg

POZOSTALE TESTY ZK (Tabela 4.1 Fernandez, te same V/A_inj): Test 2: Ti=278.5 K, m=16.23298 kg, CD=0.365; Test 3: Ti=271.5 K, m=14.10076 kg, CD=0.365; Test 4: Ti=291.3 K, m=23.62427 kg, CD=0.09 (Pe(t)= -4963.73t + 910676.22 Pa). Wykresy p(t) i m(t) dla testow 2-4 sa w pracy Fernandez str. 25-31 (tez wektorowe — mozna je wyciagnac ta sama metoda).

=== ZESTAW B (BONUS, grupa Whitmore'a USU): zimny blowdown do atmosfery, plyn CO2 (symulant N2O!) ===
Zrodlo: Solomon 2011 (raport magisterski u Whitmore'a, ten sam aparat i model NHNE co Whitmore & Chandler JPP 2010; pelny PDF otwarty). Sam artykul JPP Whitmore-Chandler (doi 10.2514/1.47131) jest za paywallem — raport Solomona to otwarty odpowiednik z tego samego laboratorium.
- Zbiornik: butla aluminiowa rozmiar K, dno plaskie, V = 0.0498 m3 (49.9 L); izolowany, wazony na belkach tensometrycznych
- Plyn: CO2 nasycone (UWAGA: nie N2O — do walidacji rdzenia termodynamicznego przy innym plynie), m0 = 12.76 kg, T0 = 274.25 K (pomiar na dnie zbiornika)
- Pojedynczy wtryskiwacz: d = 0.178 in = 4.521 mm (A = 1.605e-5 m2), Cd = 0.8, wyplyw do atmosfery Pamb = 85.9 kPa (4500 ft, Logan UT)
- P poczatkowe MIERZONE ~4.02 MPa (odczyt z wykresu) — o ~0.5 MPa wyzsze niz P_sat(274.25 K) z powodu STRATYFIKACJI temperatury (czujnik P na gorze przy cieplejszej parze, termopara na dole przy zimniejszej cieczy) — wazny caveat opisany w raporcie str. 22
- Koniec fazy cieklej ~20-22 s
p(t) cold flow [MPa] (odczyt pikselowy fig. 4.2, +-2-3%): t=0: ~4.02 | 2.5: 3.72 | 5: 3.67 | 7.5: 3.63 | 10: 3.55 | 12.5: 3.44 | 15: 3.34 | 17.5: 3.24 | 20: 3.14 | 22.5: 2.99 | 25: 2.65 | 27.5: 2.31 | 30: 2.04
T(t) cold flow [K] (fig. 4.3, +-1 K; poczatkowy wzrost = mieszanie warstw): t=0: 274.25 | 2.5: 277.7 | 5: 278.0 | 7.5: 276.6 | 10: 275.4 | 12.5: 273.9 | 15: 272.9 | 17.5: 271.9 | 20: 271.0 | 22.5: 268.9 | 25: 265.2 | 27.5: 260.2 | 30: 255.3
m(t) cold flow [kg] (fig. 4.4, +-0.15 kg): t=0: 12.76 | 2.5: 11.16 | 5: 10.15 | 7.5: 9.15 | 10: 8.04 | 12.5: 6.98 | 15: 5.93 | 17.5: 4.96 | 20: 3.99 | 22.5: 3.63 | 25: 3.20 | 27.5: 2.78 | 30: 2.41

METODA ODCZYTU: Zestaw A — ekstrakcja wspolrzednych krzywych wprost z wektorowych polecen rysowania PDF (pymupdf get_drawings), kalibracja po srodkach etykiet osi; dokladnosc zdominowana przez kalibracje, ~+-0.5-1%. Zgodnosc dwoch niezaleznych digitalizacji tej samej krzywej (Zimmerman vs Fernandez) <1%. Zestaw B — figury rastrowe, detekcja pikseli koloru serii z maska legend, +-2-3%.

CZEGO NIE MA: eksperymentalnego T(t) dla testow ZK (nie mierzono w zbiorniku); pelnego PDF Whitmore & Chandler JPP 2010 (paywall AIAA) — ale warunki ich zimnych przeplywow sa w otwartym raporcie Solomona z tej samej grupy. Pliki robocze (PDF-y i PNG figur) w /private/tmp/claude-501/-Users-shiverick/e35f46a8-faa5-46b4-a24d-774200d35da9/scratchpad/ (zimmerman_2013_4045.pdf, fernandez_rit_thesis.pdf, chandler_usu_gradreport.pdf, solomon_fig42/43/44.png, zimm_fig9_hi.png).

**Zrodla:**

- Zimmerman J.E., Waxman B.S., Cantwell B.J., Zilliac G.G., 'Review and Evaluation of Models for Self-Pressurizing Propellant Tank Dynamics', AIAA 2013-4045, 2013 — Tabele 2/3/4 (str. 13-14, 18), Fig. 9 (str. 15); pelny PDF: https://web.stanford.edu/~cantwell/Selected_Publications/Liquifying%20hybrid%20fuels,%20hybrid%20rocket%20design,%20small%20thrusters,%20propulsion%20designs%20for%20Mars/Review%20and%20evaluation%20of%20models%20for%20self-pressurizing%20propellant%20tank%20dynamics%20AIAA%202013-4045.pdf
- Fernandez M.M., 'Propellant Tank Pressurization Modeling for a Hybrid Rocket', praca magisterska, Rochester Institute of Technology, 2009 — rozdz. 4-1, Tabela 4.1 (str. 20-21), Fig. 4.2.1a/4.2.1b (str. 22); strona: https://repository.rit.edu/theses/7111/ ; PDF: https://repository.rit.edu/cgi/viewcontent.cgi?article=8116&context=theses
- Solomon B.J., 'Engineering Model to Calculate Mass Flow Rate of a Two-Phase Saturated Fluid Through An Injector Orifice', Utah State University, All Graduate Plan B Reports 110, 2011 (grupa S. Whitmore'a) — rozdz. 4.1-4.3, Fig. 4.2/4.3/4.4 (str. 23-24), listing MATLAB (str. 35-36); strona: https://digitalcommons.usu.edu/gradreports/110/ ; PDF: https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=1110&context=gradreports
- Zilliac G., Karabeyoglu M.A., 'Modeling of Propellant Tank Pressurization', AIAA 2005-3549, 2005 — oryginal danych eksperymentalnych (paywall: https://arc.aiaa.org/doi/abs/10.2514/6.2005-3549); warunki i przebiegi odtworzone z dwoch pierwszych zrodel
- Whitmore S.A., Chandler S.N., 'Engineering Model for Self-Pressurizing Saturated-N2O-Propellant Feed Systems', Journal of Propulsion and Power, Vol. 26, No. 4, 2010, s. 706-714 (paywall: https://arc.aiaa.org/doi/10.2514/1.47131); otwarty odpowiednik danych z tego samego laboratorium = raport Solomona

## Dyer/Waxman wtryskiwacz (pewnosc: wysoka)

DANE DO TESTU WALIDACYJNEGO WTRYSKIWACZA N2O (model NHNE/Dyer)

=== MODEL NHNE — POSTAĆ RÓWNANIA (z poprawką!) ===
Doktorat Waxmana, rozdz. 2, równ. (2.73)-(2.76), s. 78-79:
mdot_NHNE = A * [ k/(1+k) * mdot_SPI + 1/(1+k) * mdot_HEM ],  k = sqrt((P1-P2)/(Pv-P2))
Dla nasycenia (P1=Pv): k=1 → wagi po 1/2.
UWAGA: w oryginalnym artykule Dyera (AIAA 2007-5702) wagi są ZAMIENIONE MIEJSCAMI (błąd drukarski) — poprawkę udokumentował Solomon (USU 2011), potwierdzają Waxman (2014, równ. 2.76) i Wymann (ETH 2021, przy równ. 2.30). W symulatorze używać postaci jak wyżej: przy dużym k (duży nadklad ciśnienia, supercharge) dominuje SPI — to jest fizycznie poprawny kierunek.
mdot_SPI = Cd*A*sqrt(2*rho_l*dP); mdot_HEM = Cd*A*rho_2*sqrt(2*(h1-h2)), izentropa do P2.

=== ZBIÓR A: Waxman 2014, Fig. 3.11 (s. 102) — pełna krzywa mdot(dP), 20 punktów ===
Wtryskiwacz nr 3: D=1,50 mm, L=18,4 mm, L/D=12,3, wlot ZAOKRĄGLONY (r=0,51 mm), pojedynczy prosty otwór (Tabela 3.1, s. 90).
Warunki: N2O, P1=704 psia (4,85 MPa), T1=7 C (280 K), supercharge P1-Pv=169 psi (1,17 MPa). Cd_SPI=0,77 (dopasowanie w zakresie jednofazowym, z tekstu pracy).
Punkty [ODCZYT CYFROWY z osadzonego rastra PDF; kalibracja osi zweryfikowana wzorem SPI — zgodność ±1%; niepewność odczytu ±1-2%]:
dP[psi](MPa) -> mdot[kg/s]:
10(0,069)->0,0148; 25(0,172)->0,0236; 50(0,345)->0,0326; 75(0,517)->0,0408; 100(0,689)->0,0468; 125(0,862)->0,0532; 150(1,034)->0,0577; 175(1,207)->0,0622; 190(1,310)->0,0647; 200(1,379)->0,0655; 210(1,448)->0,0662; 225(1,551)->0,0666; 250(1,724)->0,0674; 275(1,896)->0,0675; 300(2,068)->0,0671; 325(2,241)->0,0674; 350(2,413)->0,0676; 375(2,586)->0,0671; 400(2,758)->0,0663; 435(2,999)->0,0657.
Parametry charakterystyczne (z figury/tekstu): przejście do dwufazowego dP~195 psi (1,34 MPa); krytyczne dP~220 psi (1,52 MPa); mdot krytyczny (pozioma linia na wykresie) = 0,0652 kg/s; efektywny Cd spada do ~0,6 przy dP=330 psi (2,28 MPa) — wartość wprost z tekstu, s. 101-103.

=== ZBIÓR B: Waxman 2014, Fig. A.9 (s. 218) — mdot krytyczny vs supercharge, 9 punktów ===
Ten sam wtryskiwacz nr 3 (D=1,5 mm, L/D=12,3, zaokrąglony wlot), N2O. [Odczyt cyfrowy plateau z wykresu, ±2-3%]:
supercharge[MPa] | P1[MPa](psia) | T1[K] | mdot_kryt[kg/s]:
0,28 | 4,02(583) | 280 | 0,048±0,002 (najbliżej nasycenia)
0,55 | 4,35(631) | 281 | 0,053
0,79 | 4,70(682) | 282 | 0,059
1,17 | 4,96(719) | 281 | 0,066
1,42 | 5,28(767) | 282 | 0,073
1,85 | 5,67(823) | 281 | 0,083
2,00 | 5,87(851) | 282 | 0,085
2,27 | 6,28(911) | 283 | 0,090
2,55 | 6,56(952) | 283 | 0,094
Geometrie pozostałych wtryskiwaczy Waxmana (Tabela A.1, s. 212): (1) D=0,79/L=18,4/ostra; (2) D=1,50/L=18,4/ostra; (3) D=1,50/L=18,4/zaokrąglona; (4) D=1,50/L=18,4/fazowana 45st; (5) D=1,93/L=18,4/ostra; (6) D=1,50/L=3,2/ostra. Waxman podaje, że NHNE przewiduje mdot krytyczny w ±10% dla większości przypadków.

=== ZBIÓR C: Palacz & Cieslik (AGH!) 2021 — NASYCONY N2O, dane TABELARYCZNE z niepewnościami ===
Aerospace 8(11):317, open access CC-BY. Samosprężanie (bez supercharge): Pv=52 bar, T1=294,4 K, kryzy ostre D=1,5 mm. Tabela 2 (dokładne wartości z pracy, nie odczyt z wykresu):
Injector | L/D | dP_kryt[bar] | mdot_kryt[g/s]:
1 | 2,7 | 17,0±0,9 | 45,4±5,0
2 | 4,7 | 17,4±0,9 | 42,5±5,0
3 | 8,0 | 14,5±0,7 | 42,0±5,0
4 | 12,0 | 13,6±0,7 | 41,6±5,0
5 | 20,0 | 10,6±0,5 | 40,3±5,0
Geometria (Tabela 1): L = 4,0/7,0/12,0/18,0/30,0 mm. Cd_woda~0,9 (jednofazowo); efektywny Cd_SPI~0,45 (bo dwufazowy napływ QF~0,39-0,50 przy samosprężaniu — kluczowa przestroga dla symulatora ZORZA: przy samosprężaniu i długim przewodzie zasilającym Cd_SPI z wody NIE obowiązuje). HEM z Cd_woda przewiduje mdot krytyczny w ±12,5%. Przejście do przepływu krytycznego: P2/P1~0,60 (L/D=2,7) do ~0,75 (L/D=20).

=== UZUPEŁNIENIE: Nino & Razavi AIAA 2019-4154 (otwarty PDF na stronie Cantwella) ===
Walidacja na przypadku Waxmana: N2O, D=1,5 mm, L/D=12,3, Pi=4,36 MPa, supercharge 0,62 MPa, Ti=280 K; punkty CFD (Tabela 4): dP=0,84 MPa (przed krytycznym), 0,98 (krytyczny), 1,09 i 1,37 (za krytycznym). Cd=0,63 dla ostrych kryz (Blasius+Langhaar), błąd modelu Dyera <4% w tym przypadku.

=== CZEGO NIE UDAŁO SIĘ ZDOBYĆ ===
Surowe punkty eksperymentalne z SAMEGO artykułu Dyera (AIAA 2007-5702): PDF tylko za paywallem AIAA ARC (10.2514/6.2007-5702); brak otwartego mirrora (sprawdzone: NTRS, stanford.edu, ibb.ch, GitHub, wiki MIT). Palacz 2021 zauważa wprost: "Dyer et al. have not disclosed the details of the experimental setup" — więc nawet posiadacze PDF-u nie mają pełnej geometrii testu Dyera. Zbiory A-C w pełni zastępują te dane (Waxman to kontynuacja tego samego programu Stanford/NASA Ames, >100 testów).

Pliki lokalne (pobrane, do wglądu): /private/tmp/claude-501/-Users-shiverick/e35f46a8-faa5-46b4-a24d-774200d35da9/scratchpad/waxman_thesis.pdf (doktorat, 274 s.), waxman_ntrs.pdf (AIAA 2013-3636), palacz.pdf (MDPI 2021), solomon_wb.pdf (USU 2011, kod MATLAB NHNE z poprawką), nino_razavi.pdf (AIAA 2019-4154), twophase_hre.pdf (Wymann ETH 2021).

**Zrodla:**

- B.S. Waxman, 'An investigation of injectors for use with high vapor pressure propellants with applications to hybrid rockets', doktorat, Stanford University, 2014 — Fig. 3.11 (s.102), Fig. 3.12, Tabela 3.1 (s.90), Załącznik A: Tabela A.1-A.2 (s.212-213), Fig. A.9-A.10 (s.218). PDF: https://stacks.stanford.edu/file/druid:ng346xh6244/BenjaminWaxmanFinal-augmented.pdf (strona: https://purl.stanford.edu/ng346xh6244)
- B.S. Waxman, J.E. Zimmerman, B.J. Cantwell, G.G. Zilliac, 'Mass Flow Rate and Isolation Characteristics of Injectors for Use with Self-Pressurizing Oxidizers in Hybrid Rockets', AIAA 2013-3636, 2013 — otwarta kopia NASA NTRS: https://ntrs.nasa.gov/api/citations/20190001326/downloads/20190001326.pdf (mirror: https://www.ibb.ch/publication/N2O/AIAA%202013-3636.pdf) — te same dane co doktorat (Fig. 11, Fig. 13, Tabela 1)
- T. Palacz, J. Cieslik, 'Experimental Study on the Mass Flow Rate of the Self-Pressurizing Propellants in the Rocket Injector', Aerospace 2021, 8(11), 317, doi:10.3390/aerospace8110317 (open access CC-BY) — Tabela 1 (s.5), Tabela 2 (s.9): https://www.mdpi.com/2226-4310/8/11/317 (PDF przez Wayback: https://web.archive.org/web/2022id_/https://www.mdpi.com/2226-4310/8/11/317/pdf)
- J. Dyer, G. Zilliac, A. Sadhwani, A. Karabeyoglu, B. Cantwell, 'Modeling Feed System Flow Physics for Self-Pressurizing Propellants', AIAA 2007-5702, 2007 — TYLKO PAYWALL: https://arc.aiaa.org/doi/10.2514/6.2007-5702 (surowych punktow eksperymentalnych z tej pracy nie zdobyto)
- B.J. Solomon, 'Engineering Model to Calculate Mass Flow Rate of a Two-Phase Saturated Fluid Through an Injector Orifice', Utah State University, Graduate Plan B Report nr 110, 2011 — poprawka wag NHNE + kod MATLAB: https://digitalcommons.usu.edu/gradreports/110/ (PDF: https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=1110&context=gradreports)
- F. Nino, M. Razavi, 'Design of Two-Phase Injectors Using Analytical and Numerical Methods with Application to Hybrid Rockets', AIAA 2019-4154 — Tabela 2, Tabela 4, Cd=0.63: https://web.stanford.edu/~cantwell/AA284A_Course_Material/AA284A_Resources/Nino%20and%20Razavi,%20Design%20of%20Two-Phase%20Injectors%20Using%20Analytical%20and%20Numerical%20Methods%20with%20Application%20to%20Hybrid%20Rockets%202019-4154.pdf
- J. Wymann, 'Two-Phase Flow Effects at the Injection of Nitrous Oxide in a Hybrid Rocket Engine with a Vapor Pressurization System', praca licencjacka ETH Zurich, 2021 — potwierdzenie bledu drukarskiego w rownaniu Dyera: https://www.ibb.ch/publication/N2O/Two_Phase_Flow_Effects_at_the_Injection_of_Nitrous_Oxide_into_an_HRE.pdf

## Regresja parafiny (pewnosc: srednia)

WSPÓŁCZYNNIKI r = a·Gox^n DLA PARAFINY (wszystkie zweryfikowane w pobranych PDF-ach; jednostki podane przy każdym):

═══ 1) PARAFINA / N2O — korelacja Stanforda (linia Karabeyoglu/Peregrine) ═══
r [mm/s] = 0.155 · Gox^0.50, Gox w kg/(m²·s)  [równoważnie a = 1.55×10⁻⁴ dla r w m/s]
• Źródło pierwotne (jawny zapis): Karabeyoglu, AA284a Lecture 10 "Hybrid Rocket Propulsion Design Issues", Stanford, slajd "Regression Rate Data for Various Hybrid Propellants": "Paraffin/N2O ... r = 15.50×10⁻² Gox^0.50 (Units are mm/sec and kg/m2-sec)".
• Potwierdzenie w druku: McCormick et al., "Design, Optimization and Launch of a 3'' Diameter N2O/Aluminized Paraffin Rocket", Stanford/AIAA 2005, s.3: "Previous experimental data give values of a = 0.155 mm/s and n = 0.5 for paraffin/nitrous oxide systems" (cytują Karabeyoglu et al., AIAA JPC 2003, flight demonstrators). Dodatek: parafina z 40% Al → a większe o ~10-25%.
• Potwierdzenie niezależne: Jens et al., Acta Astronautica 128 (2016), Tabela 7: N2O/Paraffin a₀=1.55×10⁻⁴, n=0.50 (r w m/s, Gox w kg/m²s).
• ZAKRES Gox testów: NIE podany jawnie w dostępnych dokumentach (testy lab-scale Stanford ~2003). UWAGA: silnik Peregrine (N2O/parafina, 66.7 kN, skala lotna) pracował wg tej korelacji; testy naziemne wykazały stabilne spalanie TYLKO do Gox ≈ 650 kg/(m²·s) — patrz granica zalewania niżej. Zakres misji 150-490 kg/m²s mieści się poniżej tej granicy i w obszarze stosowania korelacji w projektach klasy Peregrine, ale formalnego przedziału kalibracji brak w otwartych źródłach.

═══ 2) PARAFINA / N2O — korelacja Grosse (Niemcy, niezależna od Stanforda) ═══
r [mm/s] = 0.132 · Gox^0.555, Gox w kg/(m²·s)  [a = 1.32×10⁻⁴ dla r w m/s]
• Źródło pierwotne: M. Grosse, "Effect of a Diaphragm on Performance and Fuel Regression of a Laboratory Scale Hybrid Rocket Motor Using Nitrous Oxide and Paraffin", AIAA 2009-5113 (45th JPC) — paper za paywallem AIAA; wartości zweryfikowane w 2 niezależnych cytowaniach:
  - Genevieve, "Development of a Hybrid Sounding Rocket Motor", praca MSc, Univ. KwaZulu-Natal, 2013, Tabela 3.1 ("Paraffin wax / N2O / 0.132×10⁻³ / 0.555 / Grosse (2009)"; jednostki tabeli: r w m/s, Gox w kg/m²s). UKZN użył tej korelacji do projektu Phoenix-1A.
  - arXiv:2302.06725 (McGill, 2023): a=1.32×10⁻⁴, n=0.555 z odwołaniem do Genevieve.
• Warunki Grosse: silnik lab. średnica ziarna 60 mm, >60 odpaleń, ciekły N2O + parafina mikrokrystaliczna 0907 (pkt krzepnięcia 84.5°C). ZAKRES Gox: niedostępny bez pełnego tekstu (paywall) — typowy lab-scale, prawdopodobnie <350 kg/m²s; NIE potwierdzę pokrycia 150-490.

═══ 3) PARAFINA SP-1a / GOX (kandydat z zapytania — UWAGA: tlen gazowy, NIE N2O) ═══
r̄ [mm/s] = 0.488 · Ḡox^0.62, Gox w g/(cm²·s)  [w SI: r [mm/s] = 0.117·Gox^0.62, Gox w kg/m²s — przeliczenie 0.488·10^(-0.62), zgodne z tabelą w wykładzie Stanforda "Paraffin/LOX 11.70×10⁻²·G^0.62"]
• Karabeyoglu, Zilliac, Cantwell, DeZilwa, Castellucci, "Scale-Up Tests of High Regression Rate Paraffin-Based Hybrid Rocket Fuels", J. Propulsion and Power, Vol. 20, No. 6, 2004, Eq. (2). Ważna dla O/F 1.7-2.3 (poza tym Eq. (3) z korektą O/F).
• ZAKRES TESTÓW (Tabela 2 + tekst): średni Gox 7.43-36.87 g/cm²s = 74-369 kg/(m²·s); POCZĄTKOWY Gox do 102.7 g/cm²s = 1027 kg/(m²·s); ciśnienie komory 10.8-67.6 atm; dwie skale (śr. 6.1 cm Stanford i 19.1 cm NASA Ames HCF); brak zależności od ciśnienia i długości ziarna. Wg Zilliac & Karabeyoglu AIAA 2006-4504, Tabela 2: 65 testów, Gox 1.6-36.9 g/cm²s, p=1.1-6.9 MPa. → Zakres 150-369 kg/m²s POKRYTY średnim strumieniem, 369-490 tylko strumieniem początkowym (do 1027).

═══ SUROWE PUNKTY N2O/PARAFINA POKRYWAJĄCE 150-490 kg/m²s (do walidacji punktowej) ═══
• Santos et al. (UnB, Brazylia), "Regression Rate Studies of a Paraffin-Based Hybrid Rocket", COBEM 2005: silnik 500 N, śr. portu 71 mm. Tabela 1 (wtrysk 150 g/s): G=9.6-20.2 g/cm²s (96-202 kg/m²s), r=1.4-3.7 mm/s. Tabela 2 (460 g/s): G=50.2-58.5 g/cm²s (502-585 kg/m²s), r=4.3-4.6 mm/s. ZASTRZEŻENIE AUTORÓW: korelacji a,n nie wyznaczono — pomiar strumienia N2O uznali za niewiarygodny (czułość ciśnienia zbiornika na temperaturę); punkty traktować jako orientacyjne ±20-30%.
• Boughaba & Hendrick (ULB), "Regression rate study in a small Hybrid Rocket Engine using N2O/Paraffin", EUCASS 2013: Gox 41-151 kg/m²s, r=5.4-14.6 mm/s (bardzo krótkie ziarna 5-19 cm, silny entrainment, O/F 0.96-7.8) — wartości r anomalnie wysokie, bez korelacji a,n; użyteczne tylko jakościowo.

═══ GRANICA ZALEWANIA / MAKS. STRUMIEŃ (flooding) DLA PARAFINA/N2O ═══
• Jawna korelacja floodingu dla parafina/N2O NIE jest opublikowana (stan wg przeglądu literatury Fraters & Cervone).
• Empirycznie: "no stable combustion could be obtained above a mass flux level of 650 kg/s·m²" — testy naziemne Peregrine (N2O/parafina, skala pełna i laboratoryjna); źródło pierwotne: Zilliac, Waxman, Doran, Dyer, Karabeyoglu, Cantwell, "Peregrine Hybrid Rocket Motor Ground Test Results", AIAA 2012-4017; cytowane wprost w: Fraters & Cervone, "Experimental Characterization of Combustion Instabilities in High-Mass-Flux Hybrid Rocket Engines", J. Propulsion and Power 32(4), 2016 (open access via TU Delft repository).
• Reguła projektowa z literatury (tamże): maks. projektowy strumień 500-700 kg/(m²·s); TU Delft (N2O/PMMA, 300 N) testował do >1300 kg/m²s — bez całkowitego blow-off, ale z niestabilnościami i spadkiem sprawności powyżej ~500-700.
• Dolna granica: Jens et al. 2016: zalecane Gox > 50 kg/(m²·s) przez cały czas pracy (konserwatywnie; raportowano stabilną pracę nawet przy 0.43 kg/m²s).
• Dla parafiny z GOX: entrainment aktywny do początkowego Gox=1027 kg/m²s bez oznak floodingu (Karabeyoglu 2004, Conclusions).
→ Wniosek dla ZORZY: Gox0=489 kg/m²s (port 27 mm) leży ~25% poniżej empirycznej granicy stabilności 650 kg/m²s i na górnej krawędzi reguły 500-700; zapas istnieje, ale mały.

═══ PORÓWNANIE OBU KORELACJI N2O W ZAKRESIE MISJI (r w mm/s) ═══
Gox=150: Stanford 1.90, Grosse 2.13 (+12%) | Gox=300: 2.68 vs 3.13 (+17%) | Gox=490: 3.43 vs 4.11 (+20%). Rozbieżność 12-20% — typowa dla danych hybrydowych; do testów walidacyjnych zalecam pasmo [0.132·G^0.555 … 0.155·G^0.5] ±20%.

NIEDOSTĘPNE MIMO PRÓB: pełny tekst Doran et al. AIAA 2007-5352 (paywall; wg Jens 2016 Tabela 7 zawiera N2O z polimerami: HTPB a=1.88e-4/n=0.35, HDPE 1.16e-4/0.33, PMMA 1.31e-4/0.34, r w m/s); Grosse AIAA 2009-5113 pełny tekst (zakres Gox); Liu et al., "Regression rate of paraffin-based fuels in hybrid rocket motor", Aerospace Science and Technology 107 (2020) 106269 (N2O i GOX, paywall — a,n nieodczytane).

**Zrodla:**

- Karabeyoglu M.A., Zilliac G., Cantwell B.J., DeZilwa S., Castellucci P., 'Scale-Up Tests of High Regression Rate Paraffin-Based Hybrid Rocket Fuels', Journal of Propulsion and Power, Vol. 20, No. 6, 2004, Eq. 2 (r=0.488 G^0.62, mm/s, g/cm2s), Tabela 2 (Gox 7.4-36.9 g/cm2s sr., do 102.7 pocz.), PDF: https://web.stanford.edu/~cantwell/Selected_Publications/Liquifying%20hybrid%20fuels,%20hybrid%20rocket%20design,%20small%20thrusters,%20propulsion%20designs%20for%20Mars/Scale-up%20tests%20of%20high%20regression%20rate%20paraffin-based%20hybrid%20rocket%20fuels%20JPP%202004.pdf
- Zilliac G., Karabeyoglu M.A., 'Hybrid Rocket Fuel Regression Rate Data and Modeling', AIAA 2006-4504, Tabela 2 (Paraffin SP1A: a=0.488, n=0.62, 65 testow, p=1.1-6.9 MPa, Gox 1.6-36.9 g/cm2s, z tlenem), PDF: https://web.stanford.edu/~cantwell/AA284A_Course_Material/AA284A_Resources/Zilliac%20and%20Karabeyoglu%20AIAA%202006-4504%20Hybrid_Rocket_Fuel_Regression_Rate_Data_and_Modeling.pdf
- Karabeyoglu M.A., 'Lecture 10 - Hybrid Rocket Propulsion Design Issues', Stanford AA284a, slajd 'Regression Rate Data for Various Hybrid Propellants' (Paraffin/N2O: r=15.50e-2 Gox^0.50, mm/s, kg/m2s), PDF: https://web.stanford.edu/~cantwell/AA284A_Course_Material/Karabeyoglu%20AA%20284A%20Lectures/AA284a_Lecture10.pdf
- McCormick A. et al., 'Design, Optimization, and Launch of a 3-inch Diameter N2O/Aluminized Paraffin Rocket', Stanford/AIAA 2005 (s.3: a=0.155 mm/s, n=0.5 dla parafina/N2O; Al +10-25% a), PDF: https://www.privatedata.com/byb/rocketry/exp/hybrid/Hybrid_Rocket_AIAA_Paper.pdf
- Jens E.T., Cantwell B.J., Hubbard G.S., 'Hybrid rocket propulsion systems for outer planet exploration missions', Acta Astronautica 128 (2016) 119-130, Tabela 7 (N2O/Paraffin a0=1.55e-4, n=0.50, r w m/s, Gox w kg/m2s) i zalecenie Gox>50 kg/m2s, PDF: https://web.stanford.edu/~cantwell/Selected_Publications/Liquifying%20hybrid%20fuels,%20hybrid%20rocket%20design,%20small%20thrusters,%20propulsion%20designs%20for%20Mars/Hybrid%20rocket%20propulsion%20systems%20for%20outer%20planet%20exploration%20missions%20Acta%20Astronautica%202016%20.pdf
- Grosse M., 'Effect of a Diaphragm on Performance and Fuel Regression of a Laboratory Scale Hybrid Rocket Motor Using Nitrous Oxide and Paraffin', AIAA 2009-5113 (a=1.32e-4 m/s, n=0.555; wartosci za cytowaniami, pelny tekst za paywallem AIAA), https://doi.org/10.2514/6.2009-5113
- Genevieve B., 'Development of a Hybrid Sounding Rocket Motor', praca MSc, University of KwaZulu-Natal, 2013, Tabela 3.1 (zestawienie a,n: Paraffin/N2O Grosse 0.132e-3/0.555 i McCormick 0.155e-3/0.5; r w m/s, Gox w kg/m2s) — plik genevieve2013.pdf w scratchpadzie (repozytorium ResearchSpace UKZN)
- Fraters A., Cervone A., 'Experimental Characterization of Combustion Instabilities in High-Mass-Flux Hybrid Rocket Engines', Journal of Propulsion and Power 32(4), 2016, s.958-966, DOI 10.2514/1.B35485 (granica: brak stabilnego spalania N2O/parafina >650 kg/m2s wg AIAA 2012-4017; regula projektowa 500-700 kg/m2s; TU Delft N2O/PMMA do >1300 kg/m2s bez blow-off) — open access TU Delft repository, plik cervone.pdf w scratchpadzie
- Zilliac G., Waxman B.S., Doran E., Dyer J., Karabeyoglu M.A., Cantwell B., 'Peregrine Hybrid Rocket Motor Ground Test Results', AIAA 2012-4017 (zrodlo pierwotne granicy 650 kg/m2s; cytowane w Fraters&Cervone ref.6)
- Santos L.M.C. et al., 'Regression Rate Studies of a Paraffin-Based Hybrid Rocket', COBEM 2005 (UnB, Brazylia), Tabele 1-2 (N2O/parafina: G=96-202 i 502-585 kg/m2s, r=1.4-4.6 mm/s; autorzy nie wyznaczyli a,n z powodu niepewnosci pomiaru strumienia), PDF: https://www.abcm.org.br/anais/cobem/2005/PDF/COBEM2005-2529.pdf
- Boughaba K., Hendrick P., 'Regression rate study in a small Hybrid Rocket Engine using N2O/Paraffin propellants', EUCASS 2013 (ULB; Gox 41-151 kg/m2s, r 5.4-14.6 mm/s, bez korelacji), PDF: https://www.eucass.eu/component/docindexer/?task=download&id=4050
- arXiv:2302.06725, 'A computational model for the design of a nitrous oxide-paraffin wax hybrid rocket engine' (McGill; projekt: a=1.32e-4, n=0.555 za Genevieve; wlasne dopasowania HF4/HF5: a=2e-4/n=0.355, a=5e-4/n=0.156 metoda dopasowania czasu spalania — niska wiarygodnosc), https://arxiv.org/pdf/2302.06725

## CEA parafina/N2O (pewnosc: wysoka)

SPECYFIKACJA WEJŚCIA CEA (za pracami UKZN — do odtworzenia w naszym backendzie):
- Paliwo: parafina C50H102 (SASOL 0907), ΔHf = -1438.2 kJ/mol, T=298 K (Genevieve 2013 Tab. 2.3; kod RunCEA w zał. pracy Balmogima).
- Utleniacz: N2O, standardowy reaktant CEA (gaz, 298 K, ΔHf ≈ +82.05 kJ/mol; wydruk CEA: 81080 kJ/kmol).
- Równowagowy przepływ (equilibrium), komora nieskończona (IAC).
UWAGA: nasz projekt używa C25H52/C32H66 — dla CH2-parafin różnica ΔHf/CH2 jest mała; przy teście trzeba użyć DOKŁADNIE C50H102 z ΔHf=-1438.2 kJ/mol, inaczej ±2% nie zejdzie.

=== TABELA REFERENCYJNA c* [m/s], teoretyczne CEA (100%), parafina C50H102 + N2O ===
Źródło: Balmogim 2017, Rys. 3.19 (krzywe HRPC=0.90×CEA; odczyt z danych WEKTOROWYCH PDF, nie z pikseli; podzielone przez 0.90). Skala zweryfikowana 4 niezależnymi punktami tabelarycznymi: O/F=6.0→1609.6 (Genevieve Tab. E.2/F.1), O/F=6.8→1619.54 (Balmogim Tab. 3.5), O/F=7.0→1619.6 i O/F=8.0→1610.4 (Genevieve Tab. F.1) — zgodność <0.1%. Niepewność odczytu ±0.5%; zalecana tolerancja testu ±2%.
O/F  | c* @30 bar | c* @40 bar
3.0  | 1368       | 1369
3.5  | 1438       | 1438
4.0  | 1498       | 1498
4.5  | 1541       | 1541
5.0  | 1572       | 1572
5.5  | 1593       | 1594
6.0  | 1608       | 1609.6*
6.5  | 1615       | 1618
6.8  | 1617       | 1619.5*
7.0  | 1616       | 1619.6*
7.5  | 1613       | 1616
8.0  | 1606       | 1610.4*
(* = wartości wprost z opublikowanych tabel, nie z wykresu)
Zależność od ciśnienia minimalna: 30→50 bar zmienia c* o <0.3%.

=== PUNKTY KOTWICZNE Tc (temperatura komory, równowaga) ===
- O/F=6.0, 40 bar: Tc = 3211.2 K (Genevieve 2013, Tab. E.2 — dokładna wartość tabelaryczna)
- O/F=6.8, 40 bar: Tc = 3310.3 K (Balmogim 2017, Tab. 3.2, wiersz 0% Al)
- O/F=6.8, 22–28 bar: Tc = 3283.3→3306.1 K (26 bar: 3299.1 K) (Almeida 2025, Tab. 7 — pełny wydruk CEA, także Cp_eq komory 3.79 kJ/kg·K @26 bar)
- Tc,max ≈ 3251 K @30 bar wg Srivastava/Ingenito/Andriani EUCASS 2019-866 (lekko niespójne z UKZN ~3300+ K; inna entalpia parafiny — traktować jako drugorzędne)

=== PUNKTY KOTWICZNE Isp (test integralny dyszy) ===
- Pc=500 psia (34.47 bar), ε=300, równowaga: pik Isp_vac = 327.6 s przy O/F = 9.25 (Jaffe, Karabeyoglu, Evans, Zilliac, Sherburn, AIAA 2013-3968, sekcja 4/Fig. 15 — liczby podane w tekście)
- Pc=30 bar, ε=70: Isp_max = 303 s przy O/F ≈ 9 (EUCASS 2019-866, tekst do Fig. 1)
- Pc=40 bar, O/F=6.0, rozprężanie do 1.01325 bar (ε=5.51): Isp = 246.7 s, Isp_vac = 269.6 s, CF=1.5037, CF_vac=1.6433, v_e=2420.3 m/s (Genevieve 2013, Tab. E.2 — komplet do testu end-to-end)

=== OPTYMALNE O/F wg źródeł ===
- Maks. c*: O/F = 6.8–7.0 (30–50 bar; UKZN: 6.8 @30 bar, 7.0 @40–50 bar; c*max = 1617/1620/1622 m/s dla 30/40/50 bar)
- Maks. Isp (duże ε): O/F ≈ 9–9.25 (Jaffe 2013: 9.25; EUCASS 0866: 9); McGill (arXiv 2302.06725, Fig. 5.1, 27.6 bar): NASA-CEA optimum O/F ≈ 8.5 (PROPEP daje ≈6.5 — różnica przez entalpię N2O!)
- ODSTAJĄCE: McCormick 2005 (Stanford): c*max czystej parafiny 1454 m/s @ O/F=5, 24.1 bar — kod AFAL CEC, wykres kończy się na O/F=6; NIE używać jako referencji CEA równowagowej.

=== CZEGO NIE ZNALEZIONO ===
Gamma i masa cząsteczkowa produktów dla PARAFINA/N2O przy 30–40 bar NIE występują w żadnej znalezionej otwartej publikacji jako tabela (są tylko na wykresach przy 70 bar w przeglądzie Paravan 2023). Do testu gamma/M proponuję: (a) punkt kontrolny N2O/HTPB: O/F=7, Pc=25 bar → Tc=3358.1 K, M=26.534 g/mol, γ_komora=1.1494, γ_gardło=1.1474, γ_wylot(ε)=1.2274, Isp_CEA=2391.9 m/s (Heeg i in. 2020, Tab. 3, MDPI Aerospace 7(5):57 — pełna opublikowana tabela CEA); (b) pośrednio: spójność c*=f(Tc, γ, M) z powyższymi kotwicami c*/Tc. Karabeyoglu 2004 (Scale-Up Tests, JPP 20(6)) dotyczy LOX/parafiny — brak tabel N2O. arXiv 2302.06725 używa PROPEP, nie CEA; jedyna wartość CEA to optimum O/F≈8.5 @27.6 bar (wykres Fig. 5.1).

Pliki źródłowe (pobrane PDF-y): /private/tmp/claude-501/-Users-shiverick/e35f46a8-faa5-46b4-a24d-774200d35da9/scratchpad/{genevieve2013.pdf, phoenix1b_balmogim.pdf, ntrs_ivyane.pdf, eucass2019_0866.pdf, ubi_thesis.pdf, heeg2020.pdf, stanford_3in_n2o_paraffin.pdf, arxiv_2302.06725.pdf}

**Zrodla:**

- Genevieve B., 'Development of a Hybrid Sounding Rocket Motor', MSc, Univ. of KwaZulu-Natal, 2013 — Tab. 2.3 (C50H102, dHf=-1438.2 kJ/mol), Tab. E.1/E.2 (s.158: O/F=6, 40 bar, Tc=3211.2 K, c*=1609.6 m/s), Tab. F.1 (s.164: c* @40 bar dla O/F=6/7/8) — https://researchspace.ukzn.ac.za/items/4066a7ec-ff49-40ff-b599-211324b56437 (PDF: .../server/api/core/bitstreams/9533ad29-2795-4d8e-9ad8-62ec7f2dcb7d/content)
- Balmogim U., 'Design and Development of the Phoenix-1B Hybrid Rocket', MSc, UKZN, marzec 2017 — Tab. 3.2 (O/F opt=6.8, Tc=3310.3 K), Tab. 3.5 (c*=1619.54 m/s @40 bar), Rys. 3.19 (c* vs O/F, 30/40/50 bar; digitalizacja wektorowa, wartości = 0.90×CEA) — https://researchspace.ukzn.ac.za/server/api/core/bitstreams/9952f9a0-ff2c-467e-9d5a-1ee7320982ca/content
- Jaffe R.L., Karabeyoglu A., Evans B., Zilliac G., Sherburn M.S., 'Characterization and Evaluation of High Energy Hydrocarbon Additives for Paraffin-Fuel Hybrid Rockets', AIAA 2013-3968 (NASA Ames) — pik Isp_vac=327.6 s @O/F=9.25, Pc=500 psia, eps=300 — https://ntrs.nasa.gov/api/citations/20140011258/downloads/20140011258.pdf
- Srivastava S., Ingenito A., Andriani R., 'Numerical and Experimental Study of a 230 N Paraffin/N2O hybrid rocket', EUCASS 2019-866 — Isp_max=303 s @O/F=9, Tc_max=3251 K, Pc=30 bar, eps=70 — https://www.eucass.eu/doi/EUCASS2019-0866.pdf
- Almeida G.F.P.B., 'Design and fabrication of a paraffin hybrid rocket engine', MSc, Universidade da Beira Interior, sierpień 2025 — Tab. 7 (wydruk CEA: parafina/N2O, O/F=6.8, Pc=22-28 bar, Tc=3283-3306 K) — https://ubibliorum.ubi.pt/server/api/core/bitstreams/95665187-bdca-4567-9709-884db25fdaab/content
- Heeg F., Kilzer L., Seitz R., Stoll E., 'Design and Test of a Student Hybrid Rocket Engine with an External Carbon Fiber Composite Structure', Aerospace 2020, 7(5):57, doi:10.3390/aerospace7050057 — Tab. 3 (N2O/HTPB, O/F=7, 2.5 MPa: Tc=3358.1 K, M=26.534 g/mol, gamma_c=1.1494) — PDF: https://pdfs.semanticscholar.org/475e/8ab7abbcb4b357a361af1b37bd86decac0b2.pdf
- McCormick A., Hultgren E., Lichtman M., Smith J., Sneed R., Azimi S., 'Design, Optimization, and Launch of a 3-inch Diameter N2O/Aluminized Paraffin Rocket', Stanford Univ., AIAA (2005) — Fig. 1: czysta parafina c*max=1454 m/s @O/F=5, Pc=2.41 MPa (odczyt z wykresu / wartość w tekście; kod AFAL CEC — odstające) — https://www.privatedata.com/byb/rocketry/exp/hybrid/Hybrid_Rocket_AIAA_Paper.pdf
- Jean-Philyppe J., 'A computational model for the design of a nitrous oxide–paraffin wax hybrid rocket engine', arXiv:2302.06725 (McGill, 2023) — Fig. 5.1: NASA-CEA optimum O/F ok. 8.5 @27.6 bar (PROPEP: ok. 6.5); entalpie: N2O nasycona ciecz 293 K = 9.44 MJ/kmol, parafina h=-557 MJ/kmol wg ich modelu — https://arxiv.org/abs/2302.06725
- Genevieve B., Brooks M., Pitot de la Beaujardiere J., Roberts L., 'A Computational Tool for Predicting Hybrid Rocket Motor Performance', R&D Journal SAIMechE 2017, 33:56-65 (opis sprzężenia HRPC z NASA-CEA, eta_c*=0.90-0.95) — https://scielo.org.za/pdf/rd/v33/05.pdf
- Paravan C., Hashish A., Santolini V., 'Test Activities on Hybrid Rocket Engines... A Short Review', Aerospace 2023, 10(7):572, doi:10.3390/aerospace10070572 — Fig. 2-4: CEA dla C50H102 (dHf=-1438.2 kJ/mol) z N2O, ale przy 7.0 MPa i tylko wykresy — https://www.mdpi.com/2226-4310/10/7/572
- Tarifa M.C., Pizzuti L., 'Theoretical performance analysis of hybrid rocket propellants...', EUCASS 2019-488 — parafina/N2O przy 10 bar, tylko wykresy — https://www.eucass.eu/doi/EUCASS2019-0488.pdf


# WERDYKT WERYFIKATORA

# Raport weryfikacji krzyżowej — dane walidacyjne symulatora ZORZA (parafina/N2O)

## Tabela zbiorcza

| Dataset | Status | Uzasadnienie |
|---|---|---|
| **1. Whitmore-Chandler blowdown — Zestaw A (ZK Test 1)** | **DO TESTU** | Bilans masy niezależnie potwierdzony rachunkiem: mdot z m(t) w fazie ciekłej = 3.13 kg/s vs SPI z deklarowanego CdA=5.182e-5 m² i dP≈2.2–2.4 MPa = 3.02–3.15 kg/s (zgodność <4%). p(0)=4.50 = Pi=4.502 MPa; m(0)=19.4 ≈ 19.33 kg załadunku; załamanie p(t) przy ~5.0 s zgodne z t_LRO=4.91 s. Dip-odbicie przy 1.5–2.0 s to znana fizyka (początek wrzenia), nie artefakt. Wszystkie 4 URL-e żywe, PDF-y lokalnie w scratchpadzie. |
| **1. Zestaw B (Solomon, CO2 cold-flow)** | **DO TESTU** (p, m) / **ORIENTACYJNE** (T i pierwsze ~3 s) | p(t) i m(t) monotoniczne, spójne; ale początkowy wzrost T(t) (274→278 K) i P0 o ~0.5 MPa powyżej P_sat(T0) to skutek stratyfikacji — model 0D zbiornika NIE odtworzy pierwszych sekund ani startowej niespójności P/T. Testować od ~t=5 s albo z tolerancją poszerzoną na starcie. Płyn to CO2, nie N2O — tylko walidacja rdzenia termodynamicznego. |
| **2. Dyer/Waxman wtryskiwacz (Zbiory A, B, C)** | **DO TESTU** | Zakres jednofazowy Zbioru A odtwarza SPI z Cd=0.77 w granicach 2–4% (rho_l≈800 kg/m³); skalowanie sqrt(dP) idealne (0.0148·√10=0.0468 — punkt 10 psi i 100 psi na jednej krzywej SPI). Uwaga: kalibracja digitalizacji była robiona wzorem SPI, więc ta zgodność jest częściowo cyrkularna — ale plateau krytyczne (0.0652 kg/s) i Zbiór B są od niej niezależne. Kroswalidacja A↔C: Waxman przy najmniejszym supercharge 0.28 MPa daje 48±2 g/s, Palacz przy pełnym nasyceniu 40.3–45.4 g/s — spójny kierunek i rząd (dochłodzenie podnosi mdot). Tabela 2 Palacza zweryfikowana dosłownie w lokalnym PDF. Korekta wag NHNE potwierdzona w tekście Solomona (opis niespójności równania Dyera). Wszystkie URL-e żywe (MDPI 403 dla curl = blokada botów; lokalny palacz.pdf 6.2 MB jest). |
| **3. Regresja parafiny (a, n)** | **ORIENTACYJNE** (jako pasmo — nadaje się do testu przedziałowego, NIE punktowego) | Korelacje wzajemnie spójne: r(200) Stanford 2.19 vs Grosse 2.50 mm/s (×1.14), SP-1a/GOX 3.12 (×1.43) — wszystkie w granicach ×1.5. Konwersja jednostek SP-1a zweryfikowana rachunkiem (0.488·10^−0.62=0.1171 ✓). Współczynnik 15.50e-2/0.50 dla Paraffin/N2O potwierdzony bezpośrednio w PDF Lecture 10 (odkodowany z odwróconego tekstu wektorowego: „1050.15"+„05.0"), 11.70e-2/0.62 dla Paraffin/LOX tamże ✓. ALE: brak formalnego zakresu kalibracji Gox dla obu korelacji N2O (Grosse za paywallem) — dlatego tylko pasmo [Grosse…Stanford]±20%, jak proponuje dataset. Santos przy G=202: r=3.7 vs Stanford 2.20 (×1.68 — POZA ×1.5; słusznie oflagowane przez autorów jako niepewne ±20-30%). Granica 650 kg/m²s potwierdzona dosłownie w lokalnym tekście Fraters&Cervone. „Srednia" pewność datasetu — adekwatna. |
| **3. Boughaba/ULB** | **ODRZUCONE** (do liczb) | r=5.4–14.6 mm/s przy G=41–151 to ×3–7 powyżej obu korelacji — anomalne (entrainment na skrajnie krótkich ziarnach); sam dataset zaleca tylko użytek jakościowy. Nie wprowadzać do testów. |
| **4. CEA parafina/N2O** | **DO TESTU** | Wewnętrzna spójność idealna: c*·CF = 1609.6·1.5037 = 2420.4 vs ve=2420.3 m/s; Isp=ve/g0=246.8 vs 246.7 s; Isp_vac=269.7 vs 269.6 s (test end-to-end Genevieve E.2 domyka się co do 0.1). Krzywa c*(O/F) rośnie do maksimum 6.8–7.0 i opada ✓; nieczułość na ciśnienie <0.3% ✓ (fizyczne). Kotwice tabelaryczne (1609.6, 3211.2, 1619.54, 3310.3, 327.6@9.25) zweryfikowane dosłownie w lokalnych PDF-ach Genevieve/Balmogim/Jaffe. c* vs Tc: mój przelicznik frozen (γ=1.15, M=27.5–29.5) daje 1485–1543 m/s — niżej niż 1609.6, ale to oczekiwane dla równowagi (γ_eq≈1.11–1.12, M≈26.5 daje ~1590–1610) — brak sprzeczności. Odstający Srivastava (3251 K) i McCormick (1454 m/s) słusznie zdegradowane przez autora datasetu. |
| **4. gamma/M dla parafina/N2O** | **ORIENTACYJNE** | Nie istnieją w otwartych źródłach jako tabela (uczciwie zadeklarowane); punkt N2O/HTPB z Heeg 2020 to substytut z INNYM paliwem — dobry na test formuły c*=f(Tc,γ,M), zły na test wartości dla parafiny. |

## Wyniki weryfikacji URL (2026-08-09)

Wszystkie sprawdzone adresy odpowiadają: Stanford (Zimmerman, Lecture10, Nino&Razavi, Waxman stacks), NTRS ×2, RIT (202 = strona przejściowa, zasób istnieje), USU (202 j.w.), MDPI (403 dla curl = anty-bot, artykuł istnieje i lokalny PDF pobrany), abcm.org.br, arXiv, EUCASS ×2, scielo.org.za, ibb.ch, UKZN researchspace, UBI, privatedata.com. Martwych linków brak. Wszystkie deklarowane pliki lokalne istnieją w `/private/tmp/claude-501/-Users-shiverick/e35f46a8-faa5-46b4-a24d-774200d35da9/scratchpad/` — z dwoma wyjątkami-atrapami zgodnymi z deklaracjami: `whitmore_chandler.pdf` (482 B, paywall) i `mdpi_aerospace_8_317.pdf` (413 B; pełna kopia to `palacz.pdf`).

## Wykryte drobne niespójności (do uwzględnienia w testach)

1. **Zestaw 2/Zbiór A (Waxman Fig 3.11):** deklarowane T1=280 K i supercharge 1.17 MPa nie są w pełni zgodne — Pv=P1−1.17=3.68 MPa odpowiada T_sat≈277 K, a Pv(280 K)≈3.94 MPa dałoby supercharge ~0.91 MPa. Rozjazd ~3 K / ~0.25 MPa (zaokrąglenia w pracy). **Zalecenie:** w teście NHNE liczyć k z deklarowanego supercharge (P1−Pv=1.17 MPa), nie z T1 — parametr k jest na to czuły.
2. **Zestaw 1/Zestaw B:** startowa para (P0=4.02 MPa, T0=274.25 K) jest termodynamicznie niespójna (stratyfikacja, opisana w źródle) — model jednostrefowy musi dostać warunek początkowy z P0 albo z T0, nie z obu naraz; wyniki będą się różnić.
3. **Zestaw 3:** zgodność Santos ×1.68 vs Stanford wykracza poza próg ×1.5 — punkty Santosa traktować wyłącznie jako sanity check rzędu wielkości, nie jako kryterium pass/fail.
4. **Zestaw 4:** główna tabela c* to digitalizacja krzywych 0.90×CEA podzielona przez 0.90 — kotwice tabelaryczne (4 punkty, <0.1%) są mocne, ale punkty pośrednie dziedziczą założenie, że Balmogim użył dokładnie η=0.90 na całej krzywej; tolerancja testu ±2% jest adekwatna, nie zawężać.

## Werdykt końcowy

- **Testy reprodukcji twarde (pass/fail):** Zestaw A blowdown (p(t), m(t)), Waxman Zbiór A+B (krzywa mdot(dP) i plateau vs supercharge), Palacz Tabela 2 (wartości tabelaryczne z niepewnościami!), tabela c*(O/F) + komplet Genevieve E.2 (end-to-end: c*→CF→ve→Isp).
- **Testy przedziałowe:** regresja parafiny jako pasmo [0.132·G^0.555 … 0.155·G^0.5]±20% w zakresie Gox 150–490; granica floodingu 650 kg/m²s jako asercja ostrzegawcza projektowa.
- **Tylko orientacyjne:** T(t) z Zestawu B, punkty Santosa, gamma/M (substytut HTPB), Boughaba (odrzucone do liczb).
- Żadne źródło nie okazało się nieistniejące; żadna sprawdzona liczba nie okazała się przekłamana względem lokalnych kopii PDF.