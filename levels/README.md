# The levels

Each course has one book for each level. This folder says what a level must hold, and a program checks that a book holds it.

| File | What it says |
| --- | --- |
| `levels/<target>.yaml` | for each level of a language: the size, the things that the learner can do, the grammar points in order, the topics, the sounds, the signs, and the examinations beside it |
| `levels/audit-a1.md` | how far the plans of the first books reach their level, and what to change |
| `press/levels.py` | the check: `python -m press.levels [FOLDER ...]` |
| `press/method.py` | the check of each unit against the method: `python -m press.method [FOLDER ...]` |

## The names

A book is in `books/<target>/<learner>/<level>/`, and its name is `<target>-from-<learner>-<level>`: the book in `books/zh/vi/a1/` is `zh-from-vi-a1`. The levels are `a1`, `a2`, `b1`, `b2`, `c1` and `c2`. A level with two books has two parts: `b1-1` and `b1-2`. The two parts together must hold the level.

A language without a standard or an official examination has our own levels, `f1` to `f4`. Sindarin has `f1` and `f2`. Hindi has all four, and Khmer has `f1` to `f3`. They lie near A1, A2, B1 and B2, but we do not call them so. A level with two books has the parts `f3-1` and `f3-2`.

## The standard for each language

The base for all is the [CEFR](https://www.coe.int/en/web/common-european-framework-reference-languages) of the Council of Europe, with its Companion Volume of 2020. The CEFR says what a person can do. It gives no list of words, no grammar and no number of hours for a language. For these we look at the frames and examinations of each language.

| Language | Beside the CEFR | Version that we read | What to know |
| --- | --- | --- | --- |
| Vietnamese | the frame of six levels for Vietnamese as a foreign language, Thông tư 17/2015/TT-BGDĐT | 2015 | Its levels (*bậc*) 1 to 6 go with A1 to C2. It has no word numbers |
| English | A2 Key, B1 Preliminary, B2 First, C1 Advanced, C2 Proficiency (Cambridge), and IELTS | word list of A2 Key, August 2025 | IELTS says that its scores and the CEFR do not match exactly |
| Spanish | DELE A1 to C2 (Instituto Cervantes), and SIELE | calendar of DELE for 2027; pages read in December 2026 | DELE has one examination for each level. SIELE is one examination with points and stops at C1. The Plan curricular gives the forms of Spain first and marks the others. We teach the forms of Mexico first and mark those of Spain |
| Portuguese | CAPLE (Universidade de Lisboa): ACESSO, CIPLE, DEPLE, DIPLE, DAPLE and DUPLE, A1 to C2; and Celpe-Bras (Inep, Brazil) | list of CAPLE, read in December 2026; edital of Celpe-Bras for 2026/2, July 2026 | CAPLE has one examination for each level, for the Portuguese of Portugal. Celpe-Bras is one examination with four results. Its first result, *Intermediário*, lies near B1, so Brazil has no examination for A1 and A2. We teach the forms of Brazil first and mark those of Portugal |
| French | DELF A1 to B2 and DALF C1 and C2 (France Éducation international) | pages read in December 2026 | One examination for each level. The learner needs 50 of 100 points, and some points in each part. We teach the French of France first and mark the forms of Belgium, Switzerland, Québec and West Africa |
| Italian | the *Profilo della lingua italiana* (Spinelli and Parizzi, 2010); CILS (Università per Stranieri di Siena), CELI (Università per Stranieri di Perugia) and PLIDA (Società Dante Alighieri), A1 to C2 | tables of grammar of the Profilo; profile of CILS A1 and leaflet of CELI, read in December 2026; syllabus of PLIDA 2021/22 | Each of the three has one examination for each level. The Profilo stops at B2. CILS A1 asks for the *passato prossimo*. The Profilo has it in A2, and so do we |
| German | Goethe-Zertifikat A1 to C2 (Goethe-Institut), ÖSD Zertifikat A1 to C2 (Austria), telc Deutsch A1 to C2, and TestDaF for universities | description and word list of A1, word lists of A2 and B1, sample examinations of A2 to C2, read in December 2026 | Goethe, ÖSD and telc have one examination for each level. TestDaF is one examination with points from B2 to C1. The word list of B1 marks the words of Germany, Austria and Switzerland as equal. We teach the standard German of Germany first and mark the other two |
| Chinese | HSK, levels 1 to 9 | syllabus of November 2025, in use from July 2026 | The syllabus names no CEFR level. The match below is an estimate of others |
| Japanese | JLPT, and the JF Standard | report of results with CEFR levels, from December 2025 | The JLPT tests no speaking and no writing. The CEFR level in its report is for listening and reading |
| Korean | TOPIK, levels 1 to 6, and the standard curriculum for Korean (국제 통용 한국어 표준 교육과정) | table of TOPIK and CEFR, 28 December 2023; article on the curriculum, 2018 | The [table of NIIED](https://www.topik.com.tw/upload/newsDoc/202401081118175oVO.pdf), the institute behind TOPIK, links them one to one: TOPIK 1 is A1, 2 is A2, 3 is B1, 4 is B2, 5 is C1 and 6 is C2. TOPIK I tests no writing, and speaking is a separate examination |
| Hindi | the interview of ACTFL tests speaking in Hindi, on the scale of ACTFL and not of the CEFR | list of languages of the interview, December 2026 | We found no official examination with CEFR levels, so we use `f1` to `f4`. The estimate: `f1` is near A1, `f2` near A2, `f3` near B1 and `f4` near B2 |
| Khmer | the plan of Vietnam for the school subject Khmer, grades 1 to 12 (Thông tư 34/2020/TT-BGDĐT), for children who already speak Khmer | not compared yet | We found no official examination with CEFR levels, so we use `f1` to `f3`. The estimate: `f1` is near A1, `f2` near A2 and `f3` near B1 |
| Esperanto | examinations of UEA with the CEFR (KER in Esperanto) | page of 2025 with B1, B2, C1 and C2 | No examination for A1 and A2 |
| Latin | ALIRA with the scale of ACTFL, and the certificates of Euroclassica (*Vestibulum* and *Ianua*) | pages read in December 2026 | They test reading. Euroclassica gives no CEFR level. We found no examination for speaking |
| Sindarin | none | none | No standard, no examination, and nobody who grew up with it |

How they lie beside each other:

| CEFR | Vietnamese | English | Chinese, estimate | Japanese, by points | Korean | Esperanto | Latin, reading by ACTFL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | bậc 1 | no examination for adults at Cambridge | HSK 1 | N5 | TOPIK 1 | none | Novice High to Intermediate Low |
| A2 | bậc 2 | A2 Key | HSK 2 | N4, and N3 with 95 to 103 points | TOPIK 2 | none | Intermediate Mid |
| B1 | bậc 3 | B1 Preliminary | HSK 3 | N3 from 104, and N2 with 90 to 111 | TOPIK 3 | KER B1 | Intermediate High to Advanced Low |
| B2 | bậc 4 | B2 First | HSK 4 and 5 | N2 from 112, and N1 with 100 to 141 | TOPIK 4 | KER B2 | Advanced Mid |
| C1 | bậc 5 | C1 Advanced, IELTS from about 7 | HSK 6 | N1 from 142 | TOPIK 5 | KER C1 | Advanced High to Superior |
| C2 | bậc 6 | C2 Proficiency, IELTS from 8.5 | HSK 7 to 9 | none | TOPIK 6 | KER C2 | Distinguished |

Spanish needs no column: each DELE examination has the name of its CEFR level. Portuguese needs none either: CAPLE has one examination for each level from A1 to C2. French needs none: the names of DELF and DALF have the CEFR level in them. The four results of Celpe-Bras are *Intermediário*, *Intermediário Superior*, *Avançado* and *Avançado Superior*. Schools and a course plan of the foreign ministry of Brazil put them beside B1, B2, C1 and C2. This is an estimate: the edital of Inep names no CEFR level. Italian needs no column: CILS, CELI and PLIDA have one examination for each level, and CELI counts from CELI Impatto (A1) and CELI 1 (A2) to CELI 5 (C2). German needs none: the names of the examinations of Goethe, ÖSD and telc have the CEFR level in them.

This table helps to find a level. It does not say that a person who has read our book passes the examination. No examination body has read or approved our books. Do not write "HSK 1 book" or "passes N5" on a cover.

## The highest level

| Language | Highest | Why |
| --- | --- | --- |
| English, Spanish, Chinese, Vietnamese | C2 | An official frame or an examination describes this level |
| French | C2 | DALF C2 is an examination at this level. The writers of our C2 book need people who write in French as editors, and we have none yet |
| German | C2 | Goethe and ÖSD examine C2. The writers of our C2 book need people who write in German as editors, and we have none yet |
| Japanese | C2 | The CEFR describes it. But the last level with a report is C1, so nobody can check our C2 against an examination |
| Esperanto | C2 | UEA examines it. Texts for it are fewer than for a large language |
| Portuguese | C1 for now | DUPLE of CAPLE and *Avançado Superior* of Celpe-Bras lie at C2. But a C2 workshop needs two groups of people who write in Portuguese as editors, one in Brazil and one in Portugal, and we have none |
| Italian | C1 for now | CILS QUATTRO, CELI 5 and PLIDA C2 examine C2. But a C2 workshop needs people who write in Italian as editors, and we have none |
| Korean | C1 for now | TOPIK 6 goes with C2, but a C2 workshop needs people who write in Korean as editors, and we have none |
| Latin | C1, and reading comes first | There is enough to read for a whole life. But nobody speaks it from birth, and we found no examination that tests speaking. "C2 in Latin" would be a claim that nobody can check |
| Hindi | `f4`, near B2 | From `f3` only people write the books, and we have no editors in India yet |
| Khmer | `f3`, near B1 | From `f3` only people write the books, and we have no readers of Khmer yet |
| Sindarin | the second level | Tolkien left about 1,400 words, and many words of daily life are not among them. More levels would teach words that we or other fans made |

## The size of a level

All numbers count from zero, so A2 includes A1. "Use" means words from the word lists of the units: the learner can say and write them. "Know" means these words and the words that come back with a gloss in dialogues, stories, signs and menus: the learner understands them.

| Level | Books | Units | New words to use in a unit |
| --- | --- | --- | --- |
| A1 | 1 | 20 | 14 |
| A2 | 1 | 24 | 14 |
| B1 | 2 | 36 | 18 |
| B2 | 2 | 36 | 20 |
| C1 | 2 | 32 | 25 |
| C2 | 1 | 12 longer workshops with real texts | no number |

Vietnamese, English, Spanish, French, German, Chinese, Japanese and Esperanto have this shape. Portuguese, Italian, Korean and Latin have it up to C1. Sindarin has two books with 20 units. Hindi has the shape of A1 to B2 for `f1` to `f4`, with fewer new words in the first two books, because each unit brings letters too. Khmer has the same shape from `f1` to `f3`.

| Language | Words to use, A1 / A2 / B1 / B2 / C1 | Words to know, A1 / A2 / B1 / B2 / C1 / C2 | Signs |
| --- | --- | --- | --- |
| Vietnamese | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,100 / 2,500 / 4,500 / 7,000 / open | the 29 letters and 5 marks of tone, in A1 |
| English | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 / open | the alphabet, and for Chinese readers the hand, in A1 |
| Spanish | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 / open | the 27 letters and the accent mark, in A1 |
| French | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 / open | the 26 letters, the marks, *ç* and *œ*, in A1 |
| Portuguese | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 | the 26 letters, the marks and *ç*, in A1 |
| Italian | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 | the 21 letters, the five letters of guests (j, k, w, x, y) and the marks on the last letter, in A1 |
| German | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,500 / 4,500 / 7,000 / open | the 26 letters, *ä*, *ö*, *ü* and *ß*, in A1 |
| Chinese | 280 / 620 / 1,250 / 2,000 / 2,800 | 500 / 1,000 / 2,200 / 4,000 / 6,500 / 11,000 | to write 160 / 320 / 550 / 800 / 1,000 / 1,200, to read 300 / 500 / 1,000 / 1,900 / 2,600 / 3,100 |
| Japanese | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,200 / 2,800 / 5,500 / 9,000 / open | all kana in A1; kanji to read 100 / 300 / 650 / 1,100 / 2,136 |
| Korean | 280 / 620 / 1,250 / 2,000 / 2,800 | 600 / 1,300 / 2,800 / 5,000 / 8,000 | all letters of Hangul by unit 5 of A1 |
| Hindi | 235 / 560 / 1,200 / 1,900 in its four levels | 500 / 1,100 / 2,500 / 4,000 | all letters of Devanagari by unit 10 of the first book |
| Khmer | 240 / 560 / 1,200 in its three levels | 500 / 1,100 / 2,500 | the consonants and vowel signs of daily words by unit 11 of the first book |
| Esperanto | 280 / 620 / 1,100 / 1,600 / 2,200 | 500 / 900 / 1,800 / 3,000 / 4,500 / open | the 28 letters, in A1 |
| Latin | 280 / 620 / 1,000 / 1,500 / 2,000 | 450 / 900 / 1,500 / 2,800 / 4,500 | the letters and the long marks, in A1 |
| Sindarin | 270 / 510 in its two levels | 330 / 650 | the Latin letters, and 30 to 40 signs of the tengwar |

For Esperanto a word that the learner can build from known parts does not count again.

| From zero to the end of | A1 | A2 | B1 | B2 | C1 | C2 |
| --- | --- | --- | --- | --- | --- | --- |
| Hours, a near language (Esperanto or English for a European) | 100 to 120 | 200 to 260 | 400 to 490 | 600 to 650 | 800 to 950 | 1,100 and more |
| Hours, a far language (Chinese, Japanese, Korean or Vietnamese from English, English from Vietnamese) | 150 to 200 | 350 to 450 | 700 to 900 | 1,100 to 1,400 | 1,700 to 2,200 | 2,500 and more |

**Where the numbers come from.** The hours up to B2 for a near language are near the numbers that Goethe, Alliance française and Cambridge give for people from Europe. We read them on the [CEFR page of Wikipedia](https://en.wikipedia.org/wiki/Common_European_Framework_of_Reference_for_Languages), not at the schools. All other hours and all words to use are our own plan. The words to know lie beside HSK (300, 500, 1,000, 2,000, 3,600, 5,400 and 11,000 words) and beside the list of A2 Key (about 1,100 entries), and for Korean beside the standard curriculum (735, 1,835, 3,490, 5,690 and 8,055 words up to its level 5), and for other languages they are an estimate. Hours are hours of work with the book, the sound and people together. A book alone does not fill them.

**Why 14 words in a unit.** The method allows 10 to 14 new words in a unit, because each one must come back and be said from memory. Twenty units then give at most 280 words to use. This is less than the 300 words of HSK 1, and less than most A1 courses show. So an A1 book must do two more things: choose the 280 words well, and let about 16 more words in each unit be understood, in small sets and in real things, and come back in a later unit. The audit says which ones are missing.

**Why B1 and up have two books.** A book of about 20 units can be carried and finished. B1 has almost two times the hours of A2.

## What a level file holds

```yaml
target: zh
highest: c2
levels:
  a1:
    size: {books: 1, units: 20, words: {use: 280, know: 500}, signs: {write: 160, read: 300}, hours: {near: [100, 120], far: [150, 200]}}
    beside: [{name: HSK 1, version: "2025-11", how: "..."}]
    can:
      talk:
        a1-order: "Order food and drink, and say how many."
    points:
      a1-measure-words: "..."
    topics: [...]
    sound: [...]
    script: [...]
```

`can` has the skills of the CEFR: `listen`, `read`, `talk` (with a person), `tell` (alone), `write` and, from B1, `mediate` (help other people to understand a text or each other). The CEFR has lines for mediation at A1 and A2 too. We begin at B1, because before it a beginner has enough to do. `points` are the grammar points in the order of teaching. A later unit can use a point again, but no unit should use a point long before its place. B1 to C2 also have `texts`: the kinds of text that the learner reads and writes.

A1 and A2 are complete, and so are `f1` and `f2`. B1 to C2, `f3` and `f4` of Hindi, and `f2` and `f3` of Khmer, are a plan: the writer of such a book adds points before the first unit.

The can-do lines are ours. We wrote them after we had read the CEFR, and we did not copy its lines. The CEFR and its Companion Volume, the HSK syllabus and the Cambridge lists have owners. Read them, name them, compare with them, but do not copy their lines or lists into this repository.

## What a unit says

The head of a unit names what the unit covers, with the short names from the level file:

```yaml
unit: 3
covers: [a1-order, a1-buy, a1-measure-words]
```

Name a line only if the unit teaches it and lets the learner produce it. A word that stands one time in a dialogue does not cover a point. Two to five names are normal for a unit, and a review unit can name what it closes. A line can be covered in more than one unit.

`python -m press.levels` looks at all books. `python -m press.levels books/vi/en/a1` looks at one. It prints what the units cover, what is missing, and the words and signs against the size. A name that is in no level file is a fault. A missing point is a fault only when the book is finished, that means when it has all units of its level. The number of words to know is a rough count: the words of the lists and all glossed words.

The program counts names. It cannot see if a unit teaches a point well. A person must read the unit for that.

## Sources

Read in December 2026, if nothing else is written.

- Council of Europe, *Common European Framework of Reference for Languages: Companion volume*, 2020, ISBN 978-92-871-8621-8. All rights reserved. We read the [copy of the Goethe-Institut](https://www.goethe.de/resources/files/pdf342/cefr-companion-volume_eng-v2.pdf), because the site of the Council did not let our program open the file.
- 中外语言交流合作中心, the HSK syllabus of November 2025, in the [copy of the Confucius Institute of Macerata](https://confucio.unimc.it/it/certificazioni/SillaboHSK1219.pdf): words, characters and grammar of the levels 1 to 9.
- [CEFR page of Wikipedia](https://en.wikipedia.org/wiki/Common_European_Framework_of_Reference_for_Languages) and [HSK page](https://en.wikipedia.org/wiki/Hanyu_Shuiping_Kaoshi): hours of the schools, and the estimate of HSK levels against the CEFR.
- Japan Foundation, [news about the CEFR level in the JLPT report](https://www.jpf.go.jp/e/project/japanese/teach/tsushin/news/202601.html).
- Instituto Cervantes, [Plan curricular](https://cvc.cervantes.es/ensenanza/biblioteca_ele/plan_curricular/indice.htm), 2006: grammar, sounds, functions and notions of A1 to C2. We compared our order with it and copied no list.
- Instituto Cervantes, [DELE](https://cervantes.org/es/examenes/dele), calendar of 2027, and the [page about DELE in the Spanish Wikipedia](https://es.wikipedia.org/wiki/Diplomas_de_Espa%C3%B1ol_como_Lengua_Extranjera) for the parts of each examination. [SIELE](https://siele.org/en/web/guest/examenes), with the points for each level.
- France Éducation international, the pages of [DELF A1](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-a1), [A2](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-a2), [B1](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-b1) and [B2](https://www.france-education-international.fr/en/diplome/delf-tout-public/niveau-b2), and of [DALF C1](https://www.france-education-international.fr/en/article/dalf-c1) and [C2](https://www.france-education-international.fr/en/article/dalf-c2), for the parts, the times and the points.
- Eaquals and CIEP, [Inventaire linguistique des contenus clés des niveaux du CECRL](https://www.eaquals.org/wp-content/uploads/Inventaire_ONLINE_full-1.pdf), 2015: contents for French by level, A1 to C1. We compared our order with it and copied no list.
- Universidade de Lisboa, [examinations of CAPLE](https://caple.letras.ulisboa.pt/exames), and the [page about CAPLE in the English Wikipedia](https://en.wikipedia.org/wiki/CAPLE) for the CEFR level and the parts of each one.
- Inep, [edital 92 of 8 July 2026](https://abmes.org.br/arquivos/legislacoes/Edital-inep-092-2026-07-08.pdf) for Celpe-Bras 2026/2, in the copy of ABMES: the parts of the examination (3.2 and 3.3) and its four results (15.3). FUNAG, [course plan for Portuguese](http://funag.gov.br/loja/download/Cartilha%201-DIGITAL.pdf): it puts the results beside the CEFR and says that this is only near.
- Instituto Camões, the *Referencial* for Portuguese as a foreign language. Its licence allows no changed copy, so we name it and take nothing from it. We have not compared our order with it yet.
- B. Spinelli and F. Parizzi, *Profilo della lingua italiana. Livelli di riferimento del QCER A1, A2, B1, B2*, La Nuova Italia, 2010: the [tables of grammar](https://www.icalzanolombardo.edu.it/sitovecchio/wp-content/uploads/2015/03/Intercultura_STRUMENTI_Appendice-2_Strutture-grammaticali.pdf) in the copy of a school. We did not see the whole book. We compared our order with the tables and copied no list.
- Università per Stranieri di Siena, [profile of CILS A1](https://assets-eu-01.kc-usercontent.com/99f47ed3-7cfa-0152-8108-13325e6bcd07/85787f9a-1dd6-4591-a997-0b78d13a5d79/Livello%20CILS%20A1.pdf). The names and levels of the other CILS examinations: [Istituto Italiano di Cultura in Lyon](https://iiclione.esteri.it/it/lingua-e-cultura/certificazioni/).
- Università per Stranieri di Perugia, [leaflet of the certificates](https://www.unistrapg.it/sites/default/files/docs/international/unistrrapg-certifications.pdf) with the levels of CELI, and the [syllabus for A1 of the four Italian bodies](https://www.unistrapg.it/sites/default/files/docs/certificazioni/sillabo-4-enti-A1.pdf).
- Società Dante Alighieri, [syllabus of PLIDA](https://cms.plida.dante.global/wp-content/uploads/2022/11/Sillabo_della_certificazione_PLIDA-1.pdf), 2021/22.
- Goethe-Institut, [description of Goethe-Zertifikat A1](https://www.goethe.de/pro/relaunch/prf/en/Pruefungsziele_Testbeschreibung_A1_SD1.pdf) with its list of grammar and actions, and the [word list of A1](https://www.goethe.de/pro/relaunch/prf/de/A1_SD1_Wortliste_02.pdf). We compared our order with them and copied no list. For A2 and B1 we read the word lists too, and for A2 to C2 one sample examination each, for the parts and the times. The sample of C1 is from 2014, so we give no times for C1.
- [ÖSD](https://www.osd.at) and [telc](https://www.telc.net), pages with the names of their examinations. TestDaF: [page in the German Wikipedia](https://de.wikipedia.org/wiki/TestDaF) and [testdaf.de](https://www.testdaf.de).
- 국립국제교육원 (NIIED), [table of TOPIK and CEFR](https://www.topik.com.tw/upload/newsDoc/202401081118175oVO.pdf), 28 December 2023, in the copy of the examination centre in Taiwan. The site of TOPIK itself did not open.
- 김정숙 and 이정희, [the parts and the content of the standard curriculum for Korean](https://www.korean.go.kr/nkview/nklife/2018_2/28_0203.pdf), 새국어생활 28-2, 2018. It gives the number of words and grammar points of each level, not the lists.
- National Institute of Korean Language, [list of words for learners](https://www.korean.go.kr/front/etcData/etcDataView.do?mn_id=46&etc_seq=71), 2003, 5,965 entries.
- Thông tư 17/2015/TT-BGDĐT, read on two pages with laws ([luatvietnam.vn](https://luatvietnam.vn/giao-duc/thong-tu-17-2015-tt-bgddt-bo-giao-duc-va-dao-tao-97909-d1.html) and [hoatieu.vn](https://hoatieu.vn/thong-tu-17-2015-tt-bgddt-ban-hanh-khung-nang-luc-tieng-viet-dung-cho-nguoi-nuoc-ngoai-101817)), not in the state gazette.
- Language Testing International, [the ACTFL interview](https://www.languagetesting.com/oral-proficiency-interview-opi), with Hindi in its list of languages.
- UEA examinations: [edukado.net](https://edukado.net/ekzamenoj/ker/).
- [Euroclassica](https://euroclassica.eu/eccl/), ACTFL for [ALIRA](https://www.actfl.org/assessments/k-12-assessments/alira), and the [table between the scale of ACTFL and the CEFR](https://www.actfl.org/uploads/files/general/Assigning_CEFR_Ratings_To_ACTFL_Assessments.pdf).
- Cambridge English, [vocabulary list of A2 Key](https://www.cambridgeenglish.org/images/506886-a2-key-2020-vocabulary-list.pdf), August 2025, and the [IELTS page about the CEFR](https://ielts.org/organisations/ielts-for-organisations/compare-ielts/ielts-and-the-cefr).
- [Eldamo](https://eldamo.org) by Paul Strack: 1,396 Sindarin words, 944 names and 119 phrases in the lists of Tolkien's later years.

**Not opened.** The JF Standard: its site is closed until 4 January 2027. The JLPT site is closed too, so the levels of the JLPT come from the news page above. The hours of Goethe and Cambridge on their own pages, and the pages of the FSI, did not open. The guidelines of CILS (*Linee guida CILS*, 2009) did not open, so we read only its profile of A1. For French we did not read the reference level descriptions of Beacco and Porquier (Didier, A1 in 2007), which are books. For German we did not read *Profile deutsch*, which is a book.
