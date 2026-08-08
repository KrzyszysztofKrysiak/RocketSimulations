# EKSTRAKCJA FUNKCJONALNOSCI CLICKUP DO NASZEGO STOSU
**Raport dla zespolu ZORZA · 2026-08-08 · manewr identyczny jak przy PartMode i Quiverze: wyciagamy mechanike, nie wdrazamy narzedzia · rev B po audycie architektury i minimalizmu**

---

## 1. Streszczenie

Nie wdrazamy zespolu ZORZA w ClickUpa. Z ClickUpa wyciagamy mechanike koordynacyjna, ale po audycie plan jest **odwrocony i okrojony do rdzenia**: najpierw znika jedyne realne uwiazanie do ClickUpa (whiteboard "Szkic Rakiety"), potem wchodza tylko te mechaniki, ktore zespol 3–8 osob bedzie dotykal co tydzien.

**Rdzen (teraz):**
1. **Migracja "Szkicu Rakiety"** na whiteboard PROMPTER — zero nowego schematu, wszystko istnieje (`00203_whiteboards.sql`, `lib/collab/yjs-supabase-provider.ts`, `use-whiteboard.ts`, UI `components/whiteboard/`). Wygaszenie konta ClickUp to twarde kryterium i dzieje sie na poczatku, nie na koncu.
2. **Kamienie milowe** liczone wstecz od terminow zawodow (`kind='milestone'`, `hard_deadline`, `external_source` na istniejacym bycie `tasks` z `00024_workspaces_projects_tasks.sql`), osadzone w dedykowanym projekcie "koordynacja" per workspace (bo `tasks.project_id` jest NOT NULL).
3. **Zaleznosci `blocked by`** (`task_links`) z zakazem cykli, straznikiem "oba konce w tym samym workspace" i RLS zgodnym z konwencja repo.
4. **Jedna karta na scianie monitorow**: odliczanie do najblizszego terminu, co go blokuje, najgorsze zamowienie — przy czym alarm zakupowy czyta `procurement/orders.yaml` **prosto z gita**, bez drugiego magazynu w bazie.

**Laduje w repo ZORZA (git) — i tam ZOSTAJE:** wszystko, co jest trescia inzynierska albo rejestrem trwalym — rejestr decyzji (`decisions.md`), rejestr ryzyk (`risks.yaml`), procedury prob jako checklisty w `static-test/`, zalozenia w `verify/assumptions.yaml`, statusy czesci w BOM (FROZEN/DESIGN/SPEC/ORDERED/BUILT/TESTED) **oraz tablica zakupow `procurement/orders.yaml`**. Warstwa koordynacji te pliki wylacznie **referuje** (sciezka + commit) i renderuje — git = jedyne zrodlo prawdy inzynierskiej.

**Za bramka "zespol uzywal rdzenia 4 tygodnie i zglosil konkretny brak":** tabela zakupow w DB, bramki testowe jako tabela, komentarze na zadaniach z przypisaniem, obserwatorzy, zadania cykliczne (jako workflow w istniejacym silniku automatow, nie nowa tabela), intake, git-webhook BOM, instancjacja szablonu kampanii. Kazda z tych rzeczy ma w sekcji 4 zapisany warunek wejscia i poprawiony kontrakt.

**Swiadomie NIE budujemy (bez zmian po audycie):** definiowalnych statusow per kontener, generycznych pol niestandardowych (EAV), pol formulowych, hierarchii Space→Folder→List, celow z rollupem liczbowym, sledzenia czasu i metryk sprintowych ani pelnego Gantta. Uzasadnienie w sekcji 6.

---

## 2. TABELA GLOWNA

| Funkcja ClickUp | Werdykt | Jak sluzy zespolowi ZORZA |
|---|---|---|
| **Hierarchia Workspace > Space > Folder > List > task > subtask** ([Intro to the Hierarchy](https://help.clickup.com/hc/en-us/articles/13856392825367-Intro-to-the-Hierarchy), [Create nested subtasks](https://help.clickup.com/hc/en-us/articles/6304431740055-Create-nested-subtasks)) | **ROZSZERZYC.** Trzypoziomowa hierarchia `workspaces → projects → tasks` juz istnieje (`00024_workspaces_projects_tasks.sql`); dodajemy wylacznie `parent_task_id` na `tasks` (jeden poziom podzadan). Poziomy Folder i List **pomijamy** — dla 3–8 osob to pusty narzut. | Projekt = podsystem rakiety (naped, struktura, awionika, kampania prob, zakupy) + dedykowany projekt "koordynacja" na milestone'y i decyzje. Zadanie "przygotuj probe statyczna" rozbija sie na podzadania per stanowisko bez zakladania nowych kontenerow. |
| **Statusy niestandardowe per kontener z grupami Not started/Active/Done/Closed** ([Manage task statuses](https://help.clickup.com/hc/en-us/articles/6309452618647-Manage-task-statuses), [Use Done statuses](https://help.clickup.com/hc/en-us/articles/6309517280919-Use-Done-statuses)) | **POMINAC.** Twardy CHECK `todo/doing/in_review/done/blocked/cancelled` na `tasks` (`00024` + `in_review` z `00123_tasks_agent_pr_external_actors.sql`) to juz wlasciwy rozmiar slownika. Definiowalne statusy per lista to konfiguracja, ktorej nikt w 5 osob nie utrzyma. | Kluczowe rozstrzygniecie: statusy czesci **FROZEN/DESIGN/SPEC/ORDERED/BUILT/TESTED nie wchodza do tabeli zadan** — zyja w polu `status` BOM w repo ZORZA i UI moze je najwyzej lustrzanie wyswietlic z gita. Dwa slowniki statusow na jednej czesci = dryf gwarantowany. |
| **Custom Fields + Formula + Rollup** ([Intro to Custom Fields](https://help.clickup.com/hc/en-us/articles/6303536766231-Intro-to-Custom-Fields), [Custom Field types](https://help.clickup.com/hc/en-us/articles/6303499162647-Custom-Field-types), [Intro to Formula Fields](https://help.clickup.com/hc/en-us/articles/6308656424983-Intro-to-Formula-Fields)) | **POMINAC generyczny mechanizm.** Zero EAV (`field_def` + `field_value`) i zero formul. Jedyne pola domenowe, ktorych zespol potrzebuje, to pola zakupowe — a te zyja jako kolumny w `procurement/orders.yaml` w repo ZORZA (kontrakt 3.7). Tabela DB dopiero, gdy YAML udokumentowanie zawiedzie. | Dostawca JTW Rzeszow / Intergases / Techplast, numer zamowienia, koszt, ETA, needed-by — wiersze YAML czytane przez karte monitora. Masa, ciag i cisnienie NIGDY nie sa polami zadania — to `params` w gicie ZORZY. |
| **Zaleznosci Blocks/Waiting-on + kaskadowe przesuwanie dat + critical path** ([Intro to Dependency Relationships](https://help.clickup.com/hc/en-us/articles/6309155073303-Intro-to-Dependency-Relationships), [Rescheduling dependencies](https://help.clickup.com/hc/en-us/articles/6304547785367-Rescheduling-dependencies), [Critical Path and Slack Time](https://help.clickup.com/hc/en-us/articles/6310440099479-Critical-Path-and-Slack-Time)) | **ZBUDOWAC** (rdzen) lekka tabele `task_links(kind='blocks')` z RLS, straznikiem miedzy-workspace i zakazem cykli + ostrzezenie przy zamykaniu zadania oczekujacego i powiadomienie przy odblokowaniu. Badge "blocked" jest **derywowany** z krawedzi, kolumnowy status pozostaje reczny (kontrakt 3.2). Wzorce w repo gotowe: DAG z detekcja cykli (`00072_orchestra_dag_runner.sql`, `lib/automations/engine/cycle-check.ts`) — ale to DAG biegow agentow, nie mylic warstw (`00111_task_dag_workspace_project_link.sql`). Pelnego Gantta nie budujemy. | Funkcja numer jeden dla kampanii prob: lancuch "zbiornik dojechal → stanowisko zlozone → zimny przeplyw → analiza → proba statyczna" zamodelowany krawedziami; gdy dostawa z Intergases sie spoznia, zespol widzi natychmiast, ktore ogniwa lancucha to pociaga. |
| **Milestones** ([Milestones](https://help.clickup.com/hc/en-us/articles/6304458574615-Milestones)) | **ROZSZERZYC** (rdzen) `tasks` o `kind='milestone'`, `external_source` i `hard_deadline` — milestone pozostaje zadaniem (ma status, przypisanie, komentarze). Osobnej wartosci `kind='decision'` NIE dodajemy — decyzja to zwykle zadanie z `git_ref` (kontrakt 3.4). Milestone'y mieszkaja w projekcie "koordynacja" (bo `project_id` jest NOT NULL). | Terminy IREC 2027 (deadline'y dokumentacji, oplaty), Race 2 Space 2027, LRE Drawsko i Meteor jako daty zewnetrzne pierwszej klasy z odliczaniem; od nich widok liczy wstecz "najpozniejszy start" lancucha zadan. |
| **Forms z logika warunkowa i publicznym linkiem** ([Intro to Forms and Form view](https://help.clickup.com/hc/en-us/articles/6310233090711-Intro-to-Forms-and-Form-view), [Use conditional logic in Forms](https://help.clickup.com/hc/en-us/articles/30720189184791-Use-conditional-logic-in-Forms)) | **POMINAC.** W zespole 3–8 osob kazdy zglaszajacy ma konto — publiczne formularze to mechanika zgloszen zewnetrznych, ktorych ZORZA nie ma. Anomalia = plik w `static-test/` + recznie zalozone zadanie z `git_ref`; zapotrzebowanie = wiersz w `procurement/orders.yaml`. Warunki ewentualnego powrotu w kontrakcie 3.3. | Dane pomiarowe i log proby i tak ida do gita jako pliki; formularz nigdy nie bylby kanalem wprowadzania danych inzynierskich. |
| **Automations: Trigger + Conditions + Actions** ([Intro to Automations](https://help.clickup.com/hc/en-us/articles/6312102752791-Intro-to-Automations), [Use Automation Triggers](https://help.clickup.com/hc/en-us/articles/6312128853015-Use-Automation-Triggers), [Use Automation Actions](https://help.clickup.com/hc/en-us/articles/6312097314199-Use-Automation-Actions)) | **MAMY silnik — rozszerzen katalogu NIE robimy teraz.** Silnik PROMPTER jest ogolniejszy niz ClickUp (graf TRIGGER/AGENT/CONDITION/OUTPUT, snapshot przy enqueue, egzekucja falami: `00161`/`00162`, `lib/automations/engine/`, tick `app/api/cron/automations-tick/route.ts`). Wyzwalacz git-webhook "BOM sie zmienil" i akcje mutujace zadania — za bramka, z mini-kontraktem: poszerzenie CHECK na `automation_workflow_triggers.kind` + nowe rodzaje wezla OUTPUT **wewnatrz** istniejacego grafu, zero drugiego silnika (kontrakt w 4.1, U-PM.11). | Zmiane statusu w BOM robi czlonek zespolu wlasnym commitem — sam wie, co zmienil, a pozostali widza commit w repo, ktore codziennie ciagna. Zdarzenie, ktore samo sie komunikuje, nie potrzebuje webhooka. |
| **Dashboards z kartami o wlasnych zrodlach danych** ([Intro to Dashboards](https://help.clickup.com/hc/en-us/articles/6312197753239-Intro-to-Dashboards), [Intro to cards](https://help.clickup.com/hc/en-us/articles/25757497269143-Intro-to-cards)) | **MAMY fundament, ROZSZERZYC o JEDNA karte** (rdzen). Sciana monitorow: manifest `CHANNELS` (`lib/monitor/channel-catalog.ts`), layouty per user (`00184_workspace_layouts.sql`), magistrala widgetow (`lib/widget-bus/store.ts`). Rejestracja kanalu = JEDEN wpis w `CHANNELS` (klucz jest trasa, np. `/_panel/deadlines`) + JEDEN wpis compact w `lib/registries/route-compact-registry.tsx` — nie "5 miejsc" (to konwencja stron desktopu). | "Jeden ekran prawdy": odliczanie do najblizszego terminu zawodow, zadania zablokowane na sciezce do niego, zamowienia z `orders.yaml` gdzie ETA > needed-by. Karta czyta gita i baze sama — nikt nie "aktualizuje raportu". |
| **Goals/Targets z rollupem postepu** ([Create a Goal](https://help.clickup.com/hc/en-us/articles/6325733579671-Create-a-Goal)) | **POMINAC** na teraz. Brama jakosciowa briefow istnieje (`goal_briefs` w `00239`/`00248`, `lib/schemas/goalkeeper.ts`); rollup liczbowy z zadan to mechanika dla organizacji raportujacej w gore, ktorej ZORZA nie ma. | Postep zespolu mierza kamienie milowe i wyniki prob w gicie, nie procent z targetow. Gdy kiedys zajdzie potrzeba, wroci jako karta monitora, nie osobny modul. |
| **Docs + Reference Relationships (wzmianka taska w dokumencie tworzy relacje)** ([Intro to Docs](https://help.clickup.com/hc/en-us/articles/6328174371351-Intro-to-Docs), [Create and view Reference Relationships](https://help.clickup.com/hc/en-us/articles/6309152582935-Create-and-view-Reference-Relationships)) | **MAMY rdzen mocniejszy niz ClickUp, ROZSZERZYC pozniej.** Dokumenty z wersjami i twarda bramka recenzji approve/revise (`00126_office_documents.sql`, `00129_office_approve_revise_rpc.sql`, `app/api/drive/files/[id]/revise/route.ts`) — ClickUp Docs takiej bramki nie ma. Relacje doc↔task odkladamy. | Przeglady dokumentacji IREC (Project Technical Report, progress updates) przechodza przez bramke approve/revise z recenzentem — dokladnie ten rygor, ktorego wymaga dokumentacja zawodow. |
| **Whiteboards + konwersja ksztaltu w zadanie** ([Intro to Whiteboards](https://help.clickup.com/hc/en-us/articles/6326615000471-Intro-to-Whiteboards), [Add tasks and Docs to a Whiteboard](https://help.clickup.com/hc/en-us/articles/17217215332887-Add-tasks-and-Docs-to-a-Whiteboard)) | **MAMY wszystko — MIGROWAC NATYCHMIAST (Krok 1).** Tablica wspoldzielona na Yjs po Supabase Realtime ze snapshotami (`00203_whiteboards.sql`, `lib/collab/yjs-supabase-provider.ts`, `use-whiteboard.ts`, `whiteboard-awareness.ts`, UI `components/whiteboard/`) — zero nowego schematu. Akcje convert-to-task **wycinamy z zakresu**: reczne zalozenie zadania przy otwartej tablicy kosztuje sekundy; dorobimy, jesli zespol po miesiacu poprosi. | To dom dla "Szkicu Rakiety" — jedynej rzeczy, ktora dzis trzyma zespol w ClickUpie. Po przeniesieniu tablicy konto ClickUp przestaje byc potrzebne — i to jest pierwszy, nie ostatni krok manewru. |
| **Komentarze przypisywalne + Followers + @wzmianki** ([Assign comments](https://help.clickup.com/hc/en-us/articles/6311126397591-Assign-comments), [Add and remove task followers](https://help.clickup.com/hc/en-us/articles/6309004688663-Add-and-remove-task-followers), [Use mentions](https://help.clickup.com/hc/en-us/articles/6311550474263-Use-mentions)) | **ODLOZYC za bramke.** Przy 3–8 osobach wszyscy sa de facto obserwatorami wszystkiego, a @wzmianki z inboxem powiadomien juz dzialaja (`00034`/`00035`/`00039`, `lib/comments/parse-mentions.ts`, `lib/notifications/push.ts`). Korekta kontraktu: `prompt_comments` NIE przyjmie komentarzy zadan — `prompt_id` jest NOT NULL z FK do `prompts`, a RLS wisi na widocznosci promptu; jesli item wejdzie, powstaje nowa tabela `task_comments` (kontrakt 3.5). | "Otwarta kwestia" = komentarz z @wzmianka — mechanizm istnieje dzis. Jesli po miesiacu realnie ginie kontekst, wchodzi minimalny wariant: `task_comments` z `assignee_id`/`resolved_at`, bez followers i bez blokady zamkniecia. |
| **Zadania cykliczne (when Done vs On Schedule)** ([Use recurring tasks](https://help.clickup.com/hc/en-us/articles/6309885016471-Use-recurring-tasks)) | **ODLOZYC za bramke — i bez nowej tabeli.** Silnik automatow z tickiem cron juz istnieje (`00161`/`00162`, `app/api/cron/automations-tick/route.ts`): cotygodniowy rytm = jeden workflow (trigger cron → utworz zadanie / wyslij powiadomienie). Rezim on_complete odlozony (kontrakt 3.6). | Cotygodniowy przeglad tablicy zakupow, ryzyk i `verify/assumptions.yaml` na start wchodzi po prostu do agendy istniejacego spotkania zespolu; automat przypominajacy dopiero, gdy rytm realnie sie sypie. |
| **Szablony zadan/list z remapem dat** ([Intro to templates](https://help.clickup.com/hc/en-us/articles/6326144923159-Intro-to-templates), [Remap subtask due dates](https://help.clickup.com/hc/en-us/articles/6309899552535-Remap-subtask-due-dates-using-task-templates)) | **POMINAC instancjacje.** Przed IREC beda 2–4 kampanie prob; mechanizm instancjacji snapshotow jsonb dla 2–4 uzyc nie ma sensu, gdy reczne zalozenie ~6 zadan z YAML-checklisty trwa kwadrans. Zostaje sam plik YAML "kampania proby statycznej" w repo ZORZA. | Checklista kampanii (przeglad stanowiska, checklista TRR, dzien proby, analiza wynikow) z datami liczonymi wstecz od dnia proby — przepisywana w zadania recznie. |
| **Priorytety / tagi / checklisty w zadaniu** ([Set task Priorities](https://help.clickup.com/hc/en-us/articles/6304483666199-Set-task-Priorities), [Use task checklists](https://help.clickup.com/hc/en-us/articles/6309942197783-Use-task-checklists)) | **Priorytety MAMY** (CHECK `low/medium/high/urgent` na `tasks`, `00024`). **Tagi POMINAC.** **Checklisty NIE dubluja procedur:** procedura proby zyje w `static-test/PROCEDURE_*.md` (checklista markdown z rolami), a blokade dnia proby daje zwykle zadanie + `task_links` — nie osobna tabela `gates` z checklistami jsonb (kontrakt 3.8). | Odhaczanie pozycji w DB przy checklisscie w gicie to dwa zywe egzemplarze procedury — zlamanie wlasnej reguly raportu. Na stanowisku podczas proby checklista idzie na papierze/telefonie, wynik wraca commitem. |
| **Widoki zapisywane (List/Board/Calendar/Gantt/Table)** ([Intro to views](https://help.clickup.com/hc/en-us/articles/6329880717719-Intro-to-views), [Use filters to search tasks](https://help.clickup.com/hc/en-us/articles/6308875427223-Use-filters-to-search-tasks)) | **MAMY persystencje, ROZSZERZYC o jeden widok-klucz.** Uklady per user z walidacja Zod juz sa (`00184_workspace_layouts.sql`, `lib/workspace-layout/keys.ts`); panel zadan istnieje (`components/workspace/tasks-panel.tsx`, desktop `apps/implementor-desktop/src/components/workspace/pages/TeamsPage.tsx`). Budujemy jeden zapisany filtr: "co blokuje najblizsza probe/termin". Pelen Gantt i kalendarz — nie teraz. | Zespol patrzy na jedna liste przefiltrowana przez zaleznosci i status, zamiast konfigurowac piec typow widokow, ktorych nikt nie otworzy drugi raz. |
| **Workload view** ([Use Workload view](https://help.clickup.com/hc/en-us/articles/6310449699735-Use-Workload-view)) | **MAMY.** Liczniki todo/doing/blocked/done/overdue/total_open per czlonek, sortowane po najbardziej obciazonym (`app/api/workspaces/[id]/workload/route.ts`, zakladka Workload w `TeamsPage.tsx`). | Przed kazdym tygodniem kampanii widac, kto jest przeciazony — przy 3–8 osobach jedna osoba z pieticoma zadaniami krytycznymi to realne ryzyko terminu proby. |

---

## 3. Kontrakty danych dla brakow

Kazdy kontrakt rozstrzyga trzy rzeczy: minimalny schemat, powierzchnie UI i zrodlo prawdy. Regula nadrzedna: **rekord koordynacji dotykajacy danych inzynierskich MA kolumne `git_ref` (sciezka@sha), NIE MA kolumn z wartosciami inzynierskimi.** Wzorzec referencji do drzewa gita juz istnieje na `project_contexts` (`00228_project_contexts_tree_sha.sql`).

**Regula RLS (dotyczy kazdej nowej tabeli, takze tych za bramka):** konwencja repo to `enable row level security` + polityki rolowe na KAZDEJ tabeli — odczyt przez `can_view_workspace`, mutacje przez `can_edit_workspace` z warstwy `00201_workspaces_v2.sql` (wzorem `00203_whiteboards.sql`), a dla tabel wiszacych na `tasks` sciezka project→`is_workspace_member` wzorem polityk `tasks` z `00024`. Kontrakt bez sekcji RLS jest niekompletny.

### 3.1 Statusy i pola niestandardowe na zadaniach — ROZSTRZYGNIECIE: nie budujemy

Zostaje twardy CHECK z `00024_workspaces_projects_tasks.sql` (todo/doing/in_review/done/blocked/cancelled) i priorytet, ktory juz tam jest. Nie powstaje tabela `status_def` ani EAV `field_def`/`field_value`. Statusy inzynierskie czesci (FROZEN/DESIGN/SPEC/ORDERED/BUILT/TESTED) zyja wylacznie w polu `status` BOM w repo ZORZA; UI wyswietla je z gita przez referencje, nigdy nie zapisuje ich w bazie. Pola "niestandardowe" nie powstaja wcale — jedyne kandydackie pola (zakupowe) zyja w `procurement/orders.yaml` w gicie (3.7).

### 3.2 Zaleznosci i kamienie milowe (terminy zawodow wstecznie) — RDZEN

**Schemat (PROMPTER, nowa migracja):**
```sql
alter table tasks add column parent_task_id uuid references tasks(id) on delete cascade;
alter table tasks add column kind text not null default 'task'
  check (kind in ('task','milestone'));
alter table tasks add column external_source text;   -- np. 'IREC IMS 2027'
alter table tasks add column hard_deadline date;      -- data nieprzesuwalna, rozna od due_date
alter table tasks add column git_ref text;            -- 'sciezka@sha' w repo ZORZA (np. wpis w decisions.md)

create table task_links (
  from_task_id uuid not null references tasks(id) on delete cascade,  -- bloker
  to_task_id   uuid not null references tasks(id) on delete cascade,  -- oczekujacy
  kind text not null default 'blocks' check (kind in ('blocks','links')),
  created_by uuid not null references auth.users(id),
  primary key (from_task_id, to_task_id)
);
```
**Kontener:** `tasks.project_id` jest NOT NULL, a milestone'y terminow zawodow sa bytami na poziomie workspace — dlatego przy inicjalizacji workspace powstaje dedykowany projekt **"koordynacja"**, ktory jest domem milestone'ow i zadan-decyzji. NOT NULL na `project_id` NIE luzujemy: cala sciezka RLS zadan idzie przez projects→workspace i zmiana rozlazlaby sie po politykach oraz strazniku assignee z `00113_tasks_assignee_must_be_member.sql`.

**RLS i straznicy:** `task_links` dostaje RLS przez zadania (project→`is_workspace_member`) oraz straznika **"oba konce w tym samym workspace"** — trigger SECURITY DEFINER wzorem `00113_tasks_assignee_must_be_member.sql`; bez niego mozna wpiac krawedz miedzy zadaniami z dwoch roznych workspace'ow. Zakaz cykli egzekwowany przy insercie wzorem `lib/automations/engine/cycle-check.ts`.

**Jedno zrodlo "zablokowania":** badge "blocked by N" w UI jest **derywowany** z `task_links` (liczony w widoku); kolumnowy `tasks.status='blocked'` (CHECK z `00024`, pilnowany trigerem state-machine z `00123`) pozostaje reczny i NIE jest automatycznie przestawiany. Ewentualna synchronizacja tylko jednym trigerem w jedna strone — nigdy dwa mechanizmy naraz.

"Najpozniejszy start" (odpowiednik critical path z [Critical Path and Slack Time](https://help.clickup.com/hc/en-us/articles/6310440099479-Critical-Path-and-Slack-Time)) liczy widok w locie — zadnej kolumny wyliczanej w bazie. Nie mylic z DAG-iem biegow agentow (`00072_orchestra_dag_runner.sql`, `00111_task_dag_workspace_project_link.sql`) — to osobna warstwa i tak zostaje.

**UI:** panel zadan (`components/workspace/tasks-panel.tsx`) + `TeamsPage.tsx` w desktopie: badge "blocked by N" (derywowany), ostrzezenie przy zamykaniu zadania oczekujacego, romb dla milestone; karta odliczania na scianie monitorow (U-PM.4).
**Zrodlo prawdy:** DB (zaleznosci i terminy koordynacyjne to nie dane inzynierskie); daty zawodow maja `external_source` wskazujacy dokument organizatora.

### 3.3 Formularz intake — ROZSTRZYGNIECIE: wyciete

W zespole 3–8 osob kazdy zglaszajacy ma konto; publiczne formularze ClickUpa to mechanika zgloszen zewnetrznych, ktorych ZORZA nie ma, a kolumna `schema jsonb` bylaby zalazkiem kreatora formularzy, ktorego raport sam sie wyrzeka w tabeli glownej. Zamiast tego: **anomalia z proby = plik w `static-test/` w repo ZORZA + recznie zalozone zadanie z `git_ref` do logu; zapotrzebowanie zakupowe = wiersz w `procurement/orders.yaml`; ryzyko = wpis w `risks.yaml`.**

Jesli intake kiedys wroci (realne zgloszenia spoza zespolu), obowiazuje kontrakt bezpieczenstwa: INSERT anonimowy WYLACZNIE przez route rozwiazujacy `public_token` (wzorzec `app/api/p/[token]/clone/route.ts` po share_token), a przy kliencie serwisowym kazde zapytanie z wlasnym predykatem wlasciciela formularza; destylacja surowego opisu istniejacym wzorcem `lib/goalkeeper/distill.ts`.

### 3.4 Rejestr decyzji i ryzyk — ROZSTRZYGNIECIE: pliki w repo ZORZA + zwykle zadanie

Tak, dokladnie tak: **`decisions.md` i `risks.yaml` w repo ZORZA sa zrodlem prawdy**, zgodnie z planem 2026-08-08-C (decyzje R1–R8, `verify/assumptions.yaml`). Format wpisu w `decisions.md`: identyfikator (R9, R10...), pytanie, opcje, wlasciciel, termin, co blokuje, rozstrzygniecie + data. `risks.yaml`: id, opis, prawdopodobienstwo/skutek (skala 1–3), wlasciciel, mitygacja, status.

W PROMPTER decyzja otwarta to **zwykle zadanie** ("Rozstrzygnij R9") w projekcie "koordynacja" — bez osobnej wartosci enuma `kind='decision'` — z `git_ref` na plik, `hard_deadline` "po ktorym blokuje X" i krawedzia `task_links` do blokowanego zadania. Rozstrzygniecie jest **commitem** w repo ZORZA (aktualizacja `decisions.md`), a zadanie domyka recznie ten, kto commituje — bez webhooka i bez automatu-lustra. Zadnej tabeli `decisions` w bazie nie zakladamy; dzieki `hard_deadline` decyzje otwarte pojawiaja sie na karcie deadlines (U-PM.4) jak kazde inne zadanie. Recenzje wiekszych rozstrzygniec moga przejsc przez bramke approve/revise office (`00129_office_approve_revise_rpc.sql`).

### 3.5 Komentarze na zadaniach i obserwatorzy — ZA BRAMKA (kontrakt poprawiony)

Dzis wystarcza to, co jest: @wzmianki ograniczone do czlonkow workspace (`00034_prompt_comments.sql`, `00035_prompt_comment_mentions.sql`, `lib/comments/parse-mentions.ts`) i inbox powiadomien z preferencjami per rodzaj (`00039_notifications.sql`, `lib/notifications/push.ts`). "Otwarta kwestia" = komentarz z @wzmianka.

**Korekta kontraktu (blad w rev A):** `prompt_comments` NIE moze byc nosnikiem komentarzy zadan — `prompt_id` jest NOT NULL z FK do `prompts`, a RLS tej tabeli wisi na widocznosci promptu; dodanie kolumn `assignee_id`/`resolved_at` ozdobiloby komentarze promptow, ale zadnego komentarza nie daloby sie przypiac do `tasks`. Jesli item wejdzie za bramka ("po miesiacu realnie ginie kontekst"), buduje sie **nowa tabele `task_comments`** kopiujaca ksztalt watkowania z `00034` (parent_id jednopoziomowy), z RLS przez project→`is_workspace_member` (wzorzec polityk `tasks` z `00024`) i z reuse `lib/comments/parse-mentions.ts` + `lib/notifications/push.ts` jako jedynego silnika wzmianek/powiadomien. Zakres minimalny: `assignee_id`/`resolved_at` na `task_comments` — **bez** tabeli `task_followers` i **bez** twardej blokady zamkniecia zadania (to enforcement dla duzych organizacji).

### 3.6 Rytm cykliczny — ZA BRAMKA, zero nowej tabeli

Zadnej tabeli `task_recurrences` nie budujemy. Cotygodniowy przeglad zakupow, ryzyk i `verify/assumptions.yaml` wchodzi na start do agendy istniejacego spotkania zespolu. Jesli rytm realnie sie sypie, przypomnienie = **jeden workflow w istniejacym silniku automatow** (`00161`/`00162`, tick `app/api/cron/automations-tick/route.ts`): trigger cron → akcja "utworz zadanie / wyslij powiadomienie". Rezim on_complete odlozony — dla jednego cotygodniowego rytualu wystarczy on_schedule.

### 3.7 Tablica zakupow — ROZSTRZYGNIECIE: `procurement/orders.yaml` w gicie, tabela DB za bramka

Przy kampanii rzedu kilkunastu–kilkudziesieciu zamowien plik `procurement/orders.yaml` w repo ZORZA zalatwia sprawe i dziala od Kroku 0. Kolumny wiersza: `bom_ref` (`hardware/bom.yaml#<part_id>@<sha>`), `vendor` (JTW Rzeszow / Intergases / Techplast / CNC / parafina), `order_no`, `cost`, `currency`, `ordered_at`, `eta`, `needed_by`, `status` (draft/ordered/shipped/received/blocked). Karta monitora (U-PM.4) czyta YAML prosto z gita i barwi na czerwono wiersze, gdzie `eta > needed_by` albo `needed_by - today < 14 dni` bez `ordered_at`.

**Rozgraniczenie odpowiedzialnosci (bez zmian):** tozsamosc czesci i jej status inzynierski (FROZEN...TESTED) zyja w BOM; `orders.yaml` trzyma wylacznie stan **transakcji z dostawca** — dwa rozne cykle zycia, zero duplikacji. Zmiany w BOM dokonuje czlowiek commitem.

Tabela `procurement_orders` w DB + strona zakupow w desktopie (pelna rejestracja wg wzorca 5 miejsc strony desktopu) — dopiero za bramka, gdy YAML udokumentowanie zawiedzie (np. realna potrzeba powiadomien per rekord). Wtedy: migracja jednokierunkowa (plik zamrozony adnotacja "przeniesione" — nigdy dwa zywe egzemplarze) + RLS wg reguly z naglowka sekcji 3.

### 3.8 Bramki testowe — ROZSTRZYGNIECIE: bez tabeli `gates`

Tabeli `gates` z checklistami jsonb nie budujemy: odhaczanie pozycji w DB przy procedurze w gicie to DWA zywe egzemplarze procedury — zlamanie reguly nadrzednej tego raportu. Na stanowisku podczas proby nikt nie klika w Electronie; checklista idzie na papierze/telefonie, wynik wraca commitem.

**Mechanika zastepcza (rdzen, bez nowego schematu):** procedura zyje w `static-test/PROCEDURE_*.md` (checklista markdown z rolami na stanowiskach); zwykle zadanie "TRR zimny przeplyw" blokuje "dzien proby statycznej" przez `task_links` (3.2); przeglad konczy sie tagiem freeze w repo, wynik proby wraca do `static-test/`; action-itemy z przegladu = zwykle `tasks`. Tabele `gates` rozwazyc dopiero PO pierwszym zimnym przeplywie, jesli papier+commit udokumentowanie zawiedzie — wtedy z RLS wg reguly sekcji 3.

---

## 4. Mapowanie na istniejace plany

### 4.1 Kolejka robocza po audycie — rdzen i bramka

Kanaly ch.evidence / ch.preview-deck / ch.artifacts / ch.bom / ch.assembly / ch.field z planu PartMode+Quiver jeszcze nie istnieja w kodzie (w `lib/monitor/channel-catalog.ts` ich nie ma) — pozycji ZORZY **nie szeregujemy za niezbudowana kolejka U-MON innego projektu**.

**RDZEN (teraz):**

| Work item | Zakres | Priorytet | blocked_by |
|---|---|---|---|
| **U-PM.0** | Migracja "Szkicu Rakiety" na whiteboard PROMPTER (`00203` + `lib/collab/`) — zero nowego schematu; wygaszenie konta ClickUp | **P0** | — |
| **U-PM.1** | `parent_task_id` + `kind` (`task`/`milestone`) + `hard_deadline` + `external_source` + `git_ref` na `tasks` + projekt "koordynacja" per workspace (kontrakt 3.2) | **P1** | — |
| **U-PM.2** | `task_links` + RLS + straznik same-workspace (wzorzec `00113`) + zakaz cykli + ostrzezenie przy zamykaniu oczekujacego + powiadomienie `task_unblocked`; badge "blocked" derywowany | **P1** | U-PM.1 |
| **U-PM.4** | Kanal monitora **deadlines**: JEDEN wpis w `CHANNELS` (klucz-trasa, np. `/_panel/deadlines`) + JEDEN wpis compact w `lib/registries/route-compact-registry.tsx` (test kompletnosci wiaze obie mapy). Karta: odliczanie, co blokuje najblizszy termin, sekcja alarmu zakupowego czytajaca `procurement/orders.yaml` z gita | **P1** | U-PM.1, U-PM.2 |

**ZA BRAMKA** — warunek wejscia: zespol uzywal rdzenia 4 tygodnie i zglosil konkretny brak (per pozycja dopisany warunek szczegolowy):

| Work item | Zakres | Warunek wejscia |
|---|---|---|
| U-PM.3 | `procurement_orders` w DB + strona zakupow w desktopie (pelna rejestracja wg wzorca **5 miejsc strony desktopu**); migracja jednokierunkowa z `orders.yaml` | YAML udokumentowanie zawiodl (3.7) |
| U-PM.6 | Tabela `gates` + karta bramki | Po pierwszym zimnym przeplywie papier+commit zawiodl (3.8) |
| U-PM.7 | `task_comments` (NOWA tabela — nie `prompt_comments`) z `assignee_id`/`resolved_at`; bez followers i bez blokady zamkniecia | Po miesiacu realnie ginie kontekst otwartych kwestii (3.5) |
| U-PM.8 | Workflow cron w istniejacym silniku automatow (zero nowej tabeli) | Rytm cotygodniowy sypie sie bez przypomnienia (3.6) |
| U-PM.9 | Whiteboard convert-to-task (ksztalt → insert do `tasks` z referencja elementu, cel: projekt "koordynacja") | Zespol o to poprosil po miesiacu pracy na tablicy |
| U-PM.10 | Intake z publicznym linkiem | Pojawily sie realne zgloszenia spoza zespolu; wtedy kontrakt bezpieczenstwa z 3.3 |
| U-PM.11 | Git-webhook "BOM status zmienil sie" + akcje mutujace zadania — mini-kontrakt: migracja poszerzajaca CHECK na `automation_workflow_triggers.kind` (np. `task_event`) + nowe rodzaje wezla OUTPUT mutujace `tasks`, wszystko WEWNATRZ istniejacego grafu `00161`/`00162` i `lib/automations/engine/` (zero nowego silnika), wejscie webhooka wzorem `lib/webhooks/github/handle-pull-request.ts` | Ktos udokumentowanie przegapil zmiane statusu czesci w BOM |
| U-PM.12 | Instancjacja szablonu kampanii z remapem dat | Reczne przepisanie YAML→zadania (kwadrans) okazalo sie realnym kosztem przy >4 kampaniach |

### 4.2 Fazy planu ZORZA — co zespol dostaje JUZ TERAZ jako pliki w repo git

Zanim PROMPTER dorobi cokolwiek, zespol pracuje na plikach w repo ZORZA — i te pliki **pozostaja zrodlem prawdy takze po** starcie UI (z jednym wyjatkiem opisanym nizej):

1. **`decisions.md`** — rejestr decyzji otwartych R1–R8 i kolejnych, format z kontraktu 3.4. Na zawsze w gicie; PROMPTER tylko lustrzy.
2. **`risks.yaml`** — rejestr ryzyk z wlascicielem i mitygacja. Na zawsze w gicie.
3. **`static-test/PROCEDURE_*.md`** — procedury prob jako checklisty markdown z rolami na stanowiskach. Na zawsze w gicie; blokade dnia proby daje zwykle zadanie + `task_links` (3.8), zadna checklista nie jest kopiowana do DB.
4. **`verify/assumptions.yaml`** — juz w planie 2026-08-08-C; przeglad wchodzi do agendy cotygodniowego spotkania zespolu (3.6).
5. **`coordination/deadlines.md`** — daty IREC 2027 / Race 2 Space / LRE Drawsko / Meteor ze zrodlem (dokument organizatora). Status **przejsciowy**: po wdrozeniu U-PM.1 daty wchodza do DB jako zadania milestone z `external_source`, a plik zostaje jako notatka zrodlowa.
6. **`procurement/orders.yaml`** — tablica zakupow (kolumny z 3.7). **Zrodlo prawdy na czas nieokreslony** — karta monitora czyta go z gita; migracja do DB tylko za bramka U-PM.3 i wtedy jednokierunkowo (plik zamrozony adnotacja "przeniesione" — nigdy dwa zywe egzemplarze).
7. **BOM z polem `status`** (FROZEN/DESIGN/SPEC/ORDERED/BUILT/TESTED) — juz w planie; to jest i pozostaje jedyne miejsce statusu inzynierskiego czesci.

---

## 5. Kolejnosc wdrozenia z DoD per krok

Kolejnosc po audycie: najpierw wygaszenie ClickUpa (whiteboard), rownolegle pliki w gicie (zero kodu), potem najkrotsze migracje na istniejacym bycie `tasks`, na koncu jedna karta monitora. Reszta za bramka.

**Krok 0 (ten tydzien, zero kodu PROMPTER): pliki koordynacyjne w repo ZORZA.**
DoD: `decisions.md`, `risks.yaml`, `coordination/deadlines.md`, `procurement/orders.yaml` i pierwsza `static-test/PROCEDURE_COLDFLOW.md` scommitowane; zespol prowadzi decyzje i zakupy w gicie; przeglad tych plikow wpisany do agendy cotygodniowego spotkania zespolu.

**Krok 1 (U-PM.0, rownolegle z Krokiem 0): migracja "Szkicu Rakiety".**
DoD: tablica odtworzona na whiteboardzie PROMPTER (`00203_whiteboards.sql` + `lib/collab/`), zespol pracuje na niej na zywo; **konto ClickUp zespolu wygaszone — twarde kryterium konca calego manewru, spelnione na poczatku, nie na koncu.** Convert-to-task poza zakresem (reczne zalozenie zadania przy otwartej tablicy kosztuje sekundy).

**Krok 2 (U-PM.1): milestones i podzadania.**
DoD: migracja dodaje `parent_task_id`/`kind`/`hard_deadline`/`external_source`/`git_ref` (CHECK kind: `task`/`milestone`); projekt "koordynacja" tworzony per workspace; wszystkie daty z `coordination/deadlines.md` istnieja jako zadania `kind='milestone'` w projekcie "koordynacja"; panel zadan pokazuje romb i odliczanie dni. Weryfikacja: zapytanie o milestones zwraca komplet terminow IREC 2027.

**Krok 3 (U-PM.2): zaleznosci.**
DoD: `task_links` z RLS (project→`is_workspace_member`) i straznikiem same-workspace (trigger SECURITY DEFINER wzorem `00113`); lancuch "dostawa → stanowisko → zimny przeplyw → analiza → proba statyczna" zamodelowany; proba wpisania cyklu odrzucona; proba wpiecia krawedzi miedzy workspace'ami odrzucona; zamkniecie blokera generuje powiadomienie `task_unblocked` w istniejacym inboxie (`00039_notifications.sql`); przy zamykaniu zadania oczekujacego UI ostrzega; badge "blocked by N" liczony z krawedzi, kolumnowy status nietkniety.

**Krok 4 (U-PM.4): karta deadlines na scianie monitorow.**
DoD: JEDEN wpis w `CHANNELS` (`lib/monitor/channel-catalog.ts`, klucz-trasa np. `/_panel/deadlines`) + JEDEN wpis compact w `lib/registries/route-compact-registry.tsx` (test kompletnosci przechodzi); karta pokazuje: najblizszy termin z odliczaniem, liczbe zadan zablokowanych na sciezce do niego, najgorsze zamowienie z `procurement/orders.yaml` czytanego z gita (czerwone: `eta > needed_by` albo `needed_by - today < 14 dni` bez `ordered_at`). Weryfikacja wzorem "verify the verifier": karta czyta zywe dane, nie zrzut.

**Krok 5: bramka.**
Rdzen pracuje 4 tygodnie. Kazda pozycja z tabeli "ZA BRAMKA" (4.1) wchodzi wylacznie po spelnieniu swojego warunku wejscia i wedlug poprawionego kontraktu (3.3, 3.5–3.8, mini-kontrakt U-PM.11). Zadnego "przy okazji".

---

## 6. Antywzorce — czego NIE kopiowac z ClickUpa i dlaczego

1. **Drugie zrodlo prawdy inzynierskiej.** Kopiowanie BOM, parametrow czy wynikow prob do warstwy koordynacji tworzy dryf i uniewaznia gita jako zrodlo prawdy. Kontrakt jest bezwzgledny: rekord koordynacji ma `git_ref`, nie ma kolumn z wartosciami inzynierskimi. Dlatego statusy FROZEN...TESTED nigdy nie wchodza do `tasks`, checklisty procedur nie sa kopiowane do DB, a tablica zakupow zyje w gicie.

2. **Martwa tablica: przerost statusow i pol.** ClickUp pozwala definiowac osobne statusy per Space/Folder/Lista ([Manage task statuses](https://help.clickup.com/hc/en-us/articles/6309452618647-Manage-task-statuses)) i ponad dwadziescia typow pol ([Custom Field types](https://help.clickup.com/hc/en-us/articles/6303499162647-Custom-Field-types)) — w zespole 3–8 osob kazda kolumna, ktorej nikt nie aktualizuje, podkopuje zaufanie do calej tablicy. Trzymamy sie CHECK-listy statusow z `00024_workspaces_projects_tasks.sql`. Ta sama logika okroila ten plan: mechanika, ktorej nikt nie dotknie drugi raz, nie powstaje.

3. **Konfiguracja dla konfiguracji.** Pola formulowe ([Intro to Formula Fields](https://help.clickup.com/hc/en-us/articles/6308656424983-Intro-to-Formula-Fields)), punkty sprintu, mierzenie tempa i sledzenie czasu to mechanika zespolow programistycznych z koordynatorem na etacie. Zespol budujacy rakiete mierzy "czy stanowisko jest gotowe na sobote i czy zbiornik dojechal" — pojedyncze wyliczenia (dni do terminu) robi widok, nie kolumna w bazie.

4. **Ceremonie NASA jeden do jednego w piec osob.** Pelne pakiety przegladow PDR/CDR/FRR pochlaniaja tygodnie malego zespolu; wartosc daja krotkie przeglady per podsystem z checklista w gicie i freeze'em tagiem (mechanika 3.8: procedura + zwykle zadanie blokujace). Forme zewnetrzna raportow wymusza organizator zawodow — nasze narzedzie jej nie powiela.

5. **Narzedzie wymagajace ogrodnika.** Kazdy stan odswiezany recznie przez czlowieka (postep, raporty, wykresy) umrze w zespole bez etatowego koordynatora. Stany maja wynikac z gita (commity, tagi, BOM) i cronow; czlowiek dotyka narzedzia przy decyzji, odbiorze dostawy i commicie wyniku proby.

6. **Hierarchia glebsza niz potrzeba i widoki na zapas.** Poziomy Folder/List ([What are Folders](https://help.clickup.com/hc/en-us/articles/6311450560407-What-are-Folders)) oraz komplet widokow List/Board/Calendar/Gantt/Table ([Intro to views](https://help.clickup.com/hc/en-us/articles/6329880717719-Intro-to-views)) rozmywaja uwage: przy 3–8 osobach wystarcza projekty per podsystem i jeden zapisany filtr "co blokuje najblizsza probe". Kazdy dodatkowy widok to kolejna powierzchnia, ktora ktos musialby utrzymywac.

7. **Cele z rollupem jako osobny modul.** Goals/Targets ([Create a Goal](https://help.clickup.com/hc/en-us/articles/6325733579671-Create-a-Goal)) sluza organizacjom raportujacym w gore hierarchii; postep ZORZY mierza kamienie milowe i wyniki prob w gicie. Brief jakosciowy (`goal_briefs`, `00239_goal_briefs.sql`/`00248_goal_briefs.sql`) wystarcza jako brama celu; rollup liczbowy najwyzej kiedys jako karta monitora.

---

## Zapis audytu

Poprawki naniesione po dwoch audytach (architektura = ARCH, minimalizm = MIN; przy konflikcie minimalizm wygral dla pozycji nieblokujacych):

**Blokujace:**
1. **[MIN-B1] Odwrocona kolejnosc:** migracja "Szkicu Rakiety" przeniesiona z Kroku 7 na Krok 1 (U-PM.0, P0, rownolegle z plikami Kroku 0); wygaszenie konta ClickUp jest teraz kryterium poczatku, nie konca. Convert-to-task wyciety z DoD migracji (wraca jako U-PM.9 za bramka, tylko na prosbe zespolu).
2. **[MIN-B2] Plan okrojony do rdzenia:** rdzen = Krok 0 + U-PM.0 + U-PM.1 (bez `kind='decision'`) + U-PM.2 + U-PM.4; pozycje U-PM.3/5/6/7/8/10/11/12 przeniesione za bramke "zespol uzywal rdzenia 4 tygodnie i zglosil konkretny brak", kazda z zapisanym warunkiem wejscia (4.1). Sekcje 1, 2, 4 i 5 przepisane pod ten uklad; U-PM.5 (karta w ch.bom) usuniety z kolejki — alarm zakupowy wszedl jako sekcja karty deadlines.
3. **[ARCH-B1] Komentarze zadan nie moga jechac na `prompt_comments`** (`prompt_id` NOT NULL z FK do `prompts`, RLS po widocznosci promptu): kontrakt 3.5 poprawiony — jesli item wejdzie, powstaje nowa tabela `task_comments` (ksztalt watkowania z `00034`, RLS project→`is_workspace_member`), reuse `parse-mentions` i `push` jako jedynego silnika.
4. **[ARCH-B2] RLS i granty na kazdej nowej tabeli:** dodana regula nadrzedna w naglowku sekcji 3 (`can_view_workspace`/`can_edit_workspace`, sciezka project→`is_workspace_member` dla tabel na `tasks`); `task_links` dostal straznika "oba konce w tym samym workspace" (trigger SECURITY DEFINER wzorem `00113`) w kontrakcie 3.2 i DoD Kroku 3; dla intake zapisany warunek anonimowego INSERT wylacznie przez route z `public_token` (3.3).
5. **[ARCH-B3] `tasks.project_id` NOT NULL:** rozstrzygniety kontener — dedykowany projekt "koordynacja" per workspace jako dom milestone'ow, decyzji i przyszlych konwersji z whiteboardu; NOT NULL nie jest luzowany (kontrakt 3.2, DoD Kroku 2, U-PM.9).

**Wazne:**
6. **[ARCH-W1] Konwencje rejestracji zamienione:** U-PM.4 = JEDEN wpis w `CHANNELS` (klucz-trasa, np. `/_panel/deadlines`, nie identyfikator "ch.deadlines") + JEDEN wpis compact w `lib/registries/route-compact-registry.tsx`; wzorzec "5 miejsc" przypisany stronie zakupow desktopu (U-PM.3, za bramka).
7. **[ARCH-W2] Jedno zrodlo "zablokowania":** kontrakt 3.2 rozstrzyga, ze badge "blocked" jest derywowany z `task_links`, a kolumnowy `tasks.status='blocked'` pozostaje reczny; ewentualna synchronizacja tylko jednym trigerem w jedna strone.
8. **[ARCH-W3 + MIN-W7, konflikt → minimalizm] U-PM.11 (git-webhook BOM):** wyciety do udokumentowanego przegapienia zmiany statusu (MIN); mini-kontrakt ARCH zachowany przy pozycji w 4.1 na wypadek wejscia (poszerzenie CHECK `kind`, nowe rodzaje OUTPUT wewnatrz grafu `00161`/`00162`, zero drugiego silnika).
9. **[MIN-W1] U-PM.3 `procurement_orders`:** tabela DB odlozona; `procurement/orders.yaml` w gicie zostaje zrodlem prawdy, karta monitora czyta YAML z repo (3.7, 4.2 pkt 6); migracja jednokierunkowa dopiero za bramka.
10. **[MIN-W2] U-PM.6 `gates`:** tabela wycieta — checklista w DB przy procedurze w gicie to dwa zywe egzemplarze; blokade dnia proby daje zwykle zadanie + `task_links`, wynik wraca commitem (3.8); powrot mozliwy po pierwszym zimnym przeplywie.
11. **[MIN-W3] U-PM.10 intake:** obie tabele wyciete; anomalia = plik + reczne zadanie z `git_ref`, zapotrzebowanie = wiersz w `orders.yaml` (3.3); zapisany warunek i kontrakt bezpieczenstwa na wypadek powrotu.
12. **[MIN-W4] U-PM.8 `task_recurrences`:** tabela wycieta; rytm = agenda spotkania, a w razie potrzeby jeden workflow cron w istniejacym silniku automatow (3.6); przy okazji usuniete naduzycie "gotowy wzorzec `00046`".
13. **[MIN-W5] U-PM.7 followers/komentarze:** caly item za bramke; bez `task_followers` i bez blokady zamkniecia; minimalny wariant to `assignee_id`/`resolved_at` na (nowej, patrz pkt 3) tabeli `task_comments` (3.5).
14. **[MIN-W6] U-PM.12 szablon kampanii:** instancjacja z remapem dat wycieta; zostaje YAML w repo jako checklista do recznego przepisania (3.7 tabeli glownej, 4.1).

**Konsekwencje redakcyjne:** streszczenie (sekcja 1) przepisane pod rdzen+bramke i usuniecie powierzchni publicznej; wiersze tabeli glownej (Forms, Automations, Whiteboards, Komentarze, Cykliczne, Szablony, Checklisty, Custom Fields, Milestones, Dashboards) zaktualizowane do nowych werdyktow; `kind='decision'` usuniety ze schematu 3.2, a kontrakt 3.4 przepisany na zwykle zadanie z `git_ref` + `hard_deadline` bez automatu-lustra; DoD Kroku 0 uzupelniony o wpisanie przegladu plikow do agendy istniejacego spotkania.