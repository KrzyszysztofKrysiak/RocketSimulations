# BOM — konwencje

Wzorzec: Arrow-air/project-quiver. Kategorie plików: `1000-airframe`,
`2000-recovery`, `3000-propulsion`, `4000-avionics`, `5000-harness`, `6000-gse`
(+ `fasteners.yaml`, `assembly.yaml` — dojdą w Fazie 3).

Zasady:
1. 4-cyfrowe ID spina wszystko: BOM = prefiks pliku STEP (`3610_nozzle.step`)
   = etykieta w drzewie CAD = identyfikator w wynikach symulacji.
2. Pole `status` (FROZEN/DESIGN/SPEC/ORDERED/BUILT/TESTED) jest JEDYNYM źródłem
   prawdy statusu części. Żaden inny system nie trzyma własnego statusu.
3. Pole `spec` = to, czego warsztat/dostawca potrzebuje do wyceny.
4. Zakupy śledzi `procurement/orders.yaml` (wiersze wskazują ID BOM), nie BOM.
