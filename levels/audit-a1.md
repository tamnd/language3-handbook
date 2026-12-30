# The plans of the first books against their level

This page compares the seven story plans (`books/<target>/story.md`, 20 units each) with the first level in `levels/<target>.yaml`. It is for the writers of units 4 to 20. It says what is missing, what is above the level, if the words are enough, and what to change in each unit.

We read the plans in December 2026, and units 1 to 3, which are written. Only plans exist for units 4 to 20, so "the plan covers" means: the goal, the pattern or the words of this unit name the point. If the unit teaches it well, only the unit can show. No teacher and no examination body has checked this page.

## The answer in short

- **Twenty units are enough for A1.** Each point that is missing finds a place in one of the 20 units (tables below). We do not need more units.
- **More new words in a unit are not the way.** The method allows 10 to 14, and the plans already have up to 16. The plans must lose some.
- **The words to understand must do the rest.** With 14 words in a unit, the learner can use at most 280 words. That is less than the 300 words of HSK 1. So each unit also needs about 16 words that the learner only understands. They come in small sets and in real things: a sign, a menu, a form, a message.
- **The choice of words is a larger problem than their number.** The plans give words for the story (*elephant, lighthouse, sour bamboo shoots*) and forget words of each day (*Monday, blue, June, shirt, student*).
- **The same few things are missing in most plans:** a form to fill in, five sentences about oneself in writing, a fixed piece for "please say that again" in unit 1, dates and months, colours, and words for countries.

| Plan | Points at the level | In the plan | Missing | Words in the lists | Most in one unit |
| --- | --- | --- | --- | --- | --- |
| Vietnamese | 61 | 53 | 8 | 285 | 16 |
| English | 57 | 46 | 11 | 282 | 15 |
| Chinese | 60 | 51 | 9 | 297 | 15 |
| Japanese | 59 | 51 | 8 | 283 | 16 |
| Esperanto | 59 | 52 | 7 | 281 | 16 |
| Latin | 54 | 49 | 5 | 290 | 16 |
| Sindarin | 40 | 37 | 3 | about 270 | 15 |

"Points" are the can-do lines and the grammar points together. The numbers of words come from a program that counts the lists of the plans. A phrase counts as one.

## Are the words enough?

Three units are 15 percent of a book. This is what units 1 to 3 have. We counted the shorter versions that are in work now, with `python -m press.levels`. "Know" counts the words of the lists and all glossed words, so it is rough.

| Book | Words to use | Words to know | Goal for the level | Reached |
| --- | --- | --- | --- | --- |
| Vietnamese for English | 41 | 83 | 280 / 600 | 15 / 14 percent |
| English for Vietnamese | 42 | 97 | 280 / 600 | 15 / 16 percent |
| Chinese for English | 44 | 75 | 280 / 500 | 16 / 15 percent |
| Japanese for English | 42 | 74 | 280 / 600 | 15 / 12 percent |
| Esperanto for English | 48 | 95 | 280 / 500 | 17 / 19 percent |
| Latin for English | 48 | 95 | 280 / 450 | 17 / 21 percent |
| Sindarin for English | 41 | 54 | 270 / 330 | 15 / 16 percent |

So the pace is right, except in Japanese, which shows too few words to know. But two things can still go wrong. Glossed words often come one time and never again, and such a word is not known. And later units repeat words, so they add fewer. Count again after unit 10.

**Rules for the words of units 4 to 20**

1. At most 14 new words to use in a unit, and 12 is better in a unit with a hard pattern. Tables with at most 7 words.
2. No full set at one time: not seven days, ten numbers or twelve months. Teach two or three with the story. Show the others in a real thing, where the learner finds them.
3. No look-alikes in one unit. The tables below name the pairs that we found.
4. A word that only the story needs gets a gloss and no place in the list.
5. About 16 words to understand in each unit. Take them from the sets below, not from chance. Each one comes back in a later unit at least one time.

| Set | A good place | Size |
| --- | --- | --- |
| countries and languages | the form of unit 2 | 6 |
| numbers above ten, prices | menu, receipt, timetable | 5 at a time |
| days and parts of the day | opening hours, timetable | 5 at a time |
| months and dates | ticket, birthday, form | 4 at a time |
| colours | clothes, a lost thing | 4 at a time |
| clothes | a lost box, a shop | 5 |
| food and drink | menus of units 3, 6 and 13 | 6 at a time |
| shops and public places | a map, signs in a street | 6 |
| school and work | timetable, the day of a person | 5 |
| weather | a message before a trip | 5 |
| words of forms: name, address, phone, date of birth | the form | 5 |

## What to change in all plans

1. **Add `covers` to the head of each unit.** Use the names in the tables below. Then `python -m press.levels` shows what is missing.
2. **Add a form that the learner fills in.** The plans show forms. In most of them nobody writes in one.
3. **Add `write-self`.** Five sentences about oneself in writing, one time in the middle and one time at the end.
4. **Put "I do not understand, please say it again" into unit 1.** A beginner needs it from the first day. In the Vietnamese plan *không hiểu* comes in unit 11, in the Chinese plan 懂 comes in unit 19, and the Latin plan has nothing for it.
5. **Add one exercise of doing.** The voice says a short request, and the learner does it, draws it or points.
6. **A review every sixth unit.** The Vietnamese and English plans have reviews in units 6, 12, 18 and 20, and the Sindarin plan in 6, 12 and 20. The others have only 6 and 20. There, let units 12 and 18 close with a short review of the units before. A review unit names in `covers` what it closes.
7. **Units 1 to 3 are written.** Changes there must be small: one fixed piece, one list to read, one word fewer in a table.

How to read the tables: names in the second column are in the plan now, without the `a1-` in front. Names after **Adds** come in with the change. All names together are the level. "Add" with single words means words to understand, if the line does not say "teach". "Understood only" means: take the word out of the list and give it a gloss.

## Vietnamese

**Missing:** *và* and *với*, more than one person (*các, chúng tôi, tụi em*), *chưa* and *rồi*, *đang*, colours, a form, a phone number, *tôi* for forms and strangers. **Above A1:** *nếu ... thì* (unit 16) and *nên* for advice (unit 17). *Bị đau đầu* is right as a fixed piece. **Words:** units 3, 4, 5, 8, 14, 15, 16 and 17 have 15 or 16. **Look-alikes and sets:** ten numbers in unit 5, seven days in unit 8.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `pronouns` | Teach the name of a letter only for the name of the learner: *Em tên là Anna, a, nờ, nờ, a*. Add *Xin lỗi, chị nói lại được không?* as one piece, and *khoẻ không?* as a second greeting. **Adds** `repair`. |
| 2 | `person`, `la`, `khong-phai-la`, `question-stay`, `ha-a`, `tell-self` | Countries: give six in the form to read, not only *Anh* and *Mỹ*, and let the learner say the right one. Say in one line that a form and an office use *tôi*. |
| 3 | `order`, `cho-em`, `describe-after`, `hay`, `read-menu` | Sixteen words. Let *mang về* and *ổ* be understood only. |
| 4 | `tell-thing`, `nay-kia-do`, `cua`, `classifiers` | Use the counting words with a number too: *hai cái ghế, ba con chó*. Join two things with *và*. Let *phin, kia* and *ghế* be understood only, and take *bốn, năm, sáu* from unit 5 in their place. **Adds** `va-voi`. |
| 5 | `buy`, `numbers`, `hear-numbers`, `qua-rat-lam` | Ten numbers and *mươi, mốt, lăm, trăm* stand in one unit. Move *bốn, năm, sáu* to unit 4, and *mốt, lăm* to unit 7 with the ages. Keep *bảy* to *mười*, *mươi* and *trăm* here. Say a phone number. |
| 6 | review | Let *cà rốt* and *cà tím* be understood only. Two items here ask for unit 1. |
| 7 | `tell-people`, `co` | Say *mấy tuổi* with a real answer and an age. Teach *các em* and *chúng tôi, tụi em* with the family photo. Let *hình* wait for unit 15. **Adds** `plural`. |
| 8 | `clock`, `time` | The seven days come at once. Teach *thứ hai* and *chủ nhật*, and show that the others are numbers. Move *ngày mai* and *hôm nay* to unit 6. |
| 9 | `tell-day`, `verb-row`, `roi` | Ask *Em ăn cơm chưa? Rồi. Chưa.* It is the most common question of the day, and the plan does not have it. **Adds** `chua-roi`. |
| 10 | `way`, `command`, `place`, `hear-place`, `hear-request`, `read-sign`, `go-by-from-to` | Say how one goes: *đi bằng xe máy, đi bộ, đi xe buýt*. Do not teach *đường* as a new word here: it is known as sugar, so make the pair the joke. |
| 11 | `likes`, `muon-thich-can`, `khong-verb`, `vi`, `yes-no-question` | Make *có thích không?* the full form, and the short form the second one. Let *thử* be understood only. |
| 12 | `date`, `invite` | The twelve months are numbers, so one line is enough. Write a birthday and a date in a form. Let *voi, khỉ, hoa* be understood only, and put *tháng, sinh nhật, trước, sau* in their place. **Adds** `write-form`. |
| 13 | `duoc` | *Không có* closes *có*. Let *đậu phộng* and *nước mắm* be understood only. |
| 14 | `tell-place` | Write five sentences about the learner's own room. Leave *lầu* and *tủ lạnh* to be understood. **Adds** `write-self`. |
| 15 | `adjective-no-la` | Sixteen words. Teach the pairs in two groups, *cao, thấp* and later *trẻ, già*. Let *mắt, kiếng, hiền* be understood only, and teach three colours in their place: *đỏ, xanh, trắng*. They come back with the clothes of unit 16. |
| 16 | nothing at this level | *Nếu ... thì* belongs to A2. Keep it as one heard line and make *đang* the pattern: *Trời đang mưa. Chị đang làm gì?* The chat of this unit fits it. **Adds** `dang`. |
| 17 | `ill`, `bi-dau` | *Nên* for advice belongs to A2. Keep it as one line to understand. Say *khoẻ* and *mệt* here. |
| 18 | review | Say an invitation and an answer with *đi ... không?*, then the plan with day, time and way. Let *cát, sóng, hải sản* be understood only. |
| 19 | `read-message`, `write-message`, `nha-nhe` | Ask for a favour in the message: *Giúp em nha!* Let *khai trương, miễn phí, giảm giá* be understood only: they are for signs. **Adds** `favour`. |
| 20 | `read-story`, `hear-slow` | The talk about oneself has eight sentences: name, country, work, age, family, day, likes, a plan. |

## English

**Missing:** *me, him, her, us, them*, *our* and *their*, *that* and *those*, *have* as a pattern before unit 17, *some* and *any*, *on* and *in* with days and months, dates, a form. **Above A1:** nothing large. *Better* and *too big* are on the border and fine as words. The past (*was, went*) is not in the plan, and that is right: it opens A2. **Words:** units 1 and 5 have 15. The numbers come beside the lists, so they are more words than the lists show. **Sets:** the numbers 1 to 12 in unit 3, the days in unit 9.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `be-no` | Make *Sorry, can you say that again?* a fixed piece from the first day. **Adds** `repair`. |
| 2 | `person`, `a-an`, `be` | Give *he's, she's* and *isn't* one short exercise of saying no. Countries: teach *I'm from Vietnam, I'm Vietnamese*, and read six more. **Adds** `pronouns`. |
| 3 | `order`, `would-like`, `read-menu`, `hear-numbers` | Numbers 1 to 12 come at once. Use 1 to 6 to order, and let the others be heard. |
| 4 | `plural`, `this-that`, `tell-thing` | Teach *that* and *those* for the shelf behind Ruth. Give *men, women, children, people*, because no rule makes them. Add *black, blue* and *white* to *red*. |
| 5 | `s-of-owner`, `tell-people` | Add *our* and *their* with the photos of June. Add *have* as a pattern: *I have two sisters. She has a son.* Now it comes only in unit 17. **Adds** `possessive`, `have`. |
| 6 | review | Say an age: *The diner is thirty years old. How old are you?* Give a phone number and read one. Let *cake* and *everybody* be understood only. |
| 7 | `there-is`, `place`, `tell-place`, `hear-place` | Use *a* for the first time that one names a house and *the* after it. The walk down the street is good for this. **Adds** `the`. |
| 8 | `clock`, `present`, `time` | *At five, on Monday, in June.* The unit has only *at*. Take *from ... to ...* from the timetable of the bus. |
| 9 | `present-s`, `do-does` | The days stand in one list. Teach three with the story, and let the learner find the others in the timetable of unit 8. |
| 10 | `often`, `tell-day` | The word order is the point: *I often eat*, but *I'm often late*. |
| 11 | `likes`, `like-ing` | Say *I like it, I don't like him*. The plan has no unit for *me, him, her, us, them*. **Adds** `object-pronouns`. |
| 12 | `wh`, `want-to`, `and-but-because` | Let the learner write the interview about a friend in five sentences. **Adds** `write-self`. |
| 13 | `can` | Use *can* for a favour also: *Can you help me?* Let *oven* and *onion* be understood only. **Adds** `favour`. |
| 14 | `buy`, `adjectives` | Let *for sale* and *meeting* be understood only. |
| 15 | `ing-now`, `read-message` | The chat between Sam and Linh is good. Let the learner answer it. |
| 16 | `way`, `imperative`, `hear-request`, `read-sign` | Let *church* and *block* be understood only. |
| 17 | `ill` | *Better* is one word here, not the pattern of comparing. |
| 18 | `invite` | Add *Is there any milk? We need some bread* to the plan for the picnic. Add the months, four of them with the story, and a date. **Adds** `some-any`, `numbers`. |
| 19 | `write-message` | Add a form to fill in: name, address, phone, date of birth. The plan of unit 2 only lets the reader look at one. **Adds** `write-form`. |
| 20 | `tell-self`, `read-story`, `hear-slow` | No simple past in the book: *was* and *went* open A2. The retelling of the week stays in the present, or is heard only. |

## Chinese

**Missing:** 们 with 我 and 他, 跟, 还, 了 for a new thing, 第 before the last unit, 多大, clothes, colours, school and work, a form for oneself. **Above HSK 1:** 还是 (unit 12), 最 (15), 因为 and 为什么 (13), 别 (18), all level 2; 先 ... 然后 (9), 应该 (19) and 把 for counting (5), level 3. Level 2 is no reason to take a word out if the unit needs it. Level 3 and higher needs a better reason. **Words:** all units but 3, 4 and 5 have 15.

**Against HSK 1 of November 2025.** A program read the words from the syllabus and compared them with the lists of the plan. The reading of the file is not perfect, so take the numbers as near and not as exact.

| The 297 words of the plan | Number |
| --- | --- |
| HSK 1 | about 160 |
| HSK 2 | 55 |
| HSK 3 | 39 |
| HSK 4 to 6 | 22 |
| in no level, mostly phrases and names of dishes | about 20 |

About 120 of the 300 words of HSK 1 are not in the lists of the plan. The largest gaps:

| Group | Examples | Where they fit |
| --- | --- | --- |
| time | 上午, 中午, 小时, 去年 | units 8, 9, 16 |
| more than one person | 我们, 他们 | unit 4 |
| this and that with 个 | 这个, 那些 | unit 5 |
| places | 商店, 超市, 学校 | units 7, 10, 11 |
| people | 儿子, 学生 | units 4, 6 |
| things and food | 衣服, 面包, 苹果 | units 5, 7 |
| what people do each day | 上班, 下班 | unit 9 |
| how a thing is | 好吃, 好看, 有点儿 | unit 15 |

If these groups come in as words to understand, and words above level 3 leave the lists, the book reaches most of HSK 1. We do not say that it prepares for the examination.

**Signs.** The plan names 159 signs to write. About 120 of them are in the signs of HSK 1, 27 in HSK 2, and 12 come later. That is fine. The words of the plan show all but about 37 of the 246 signs of HSK 1. The groups above bring most of these. The level asks for 300 signs to read, so the signs, menus and chats must do this work.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `ma`, `ne` | Teach 听不懂 and 请再说一次 as two fixed pieces. 再 comes now only in unit 19. **Adds** `repair`. |
| 2 | `person`, `shi`, `bu` | Fill in the form of this unit for oneself. Let the learner find their own country in a list of six. **Adds** `write-form`. |
| 3 | `order`, `numbers`, `measure-words`, `money`, `read-menu` | The list 0 to 99 is long, but the parts are only eleven. Ask 1 to 10 here and the rest in unit 7. |
| 4 | `tell-people`, `you` | Age: 几岁 for a child and 多大 for an adult. Add 儿子 and 女儿 to be understood. Say 我们 and 他们 with 们. **Adds** `pronouns`. |
| 5 | `tell-thing`, `zhe-na`, `de`, `question-stay` | Use 这个, 那个 and 这些, 那些, not only 这 and 那. 把 is level 3 in HSK: teach 个 and 本, and let 把 be understood. Add 件 and 衣服 to the lost box. |
| 6 | `polite`, `hear-slow`, `tell-self` | Write four sentences about oneself for the new neighbour. Add 学生 and 学校. **Adds** `write-self`. |
| 7 | `buy`, `hear-numbers`, `a-little` | Add 百, 商店, 超市 and 苹果, 面包, 牛奶 to be understood. Let 酸笋 and 市场 (level 4) be understood only. Put 一点儿 after the adjective: 便宜一点儿. |
| 8 | `clock`, `time`, `read-sign` | Add 上午, 中午 and 小时 to be understood. Say a birthday: 五月八号. |
| 9 | `tell-day`, `ye-dou`, `time-place-first` | 先 ... 然后 is level 3 in HSK. Keep it as one line. Add 上班, 下班, 吃饭 and 看书. |
| 10 | `zai`, `tell-place`, `hear-place` | Add 外, 前, 后. Let 冰箱 and 锅 be understood only. |
| 11 | `way`, `go-by`, `verb-row` | Add 从 ... 到 (level 2, but the way needs it). Add 火车 and 出租车 to the signs. Give one exercise of doing what the voice says. **Adds** `hear-request`. |
| 12 | `ba-particle`, `invite` | 还是 is level 2 in HSK. It is useful for tea or coffee, so keep it as a small pattern. Say with whom: 我跟朋友一起去. 跟 and 一起 are level 2 too, but an invitation needs them. **Adds** `with`. |
| 13 | `likes`, `want`, `like-think` | 因为 and 为什么 are level 2. Keep them as fixed pieces, or give them to A2. |
| 14 | `can`, `favour` | Let 游泳 and 教 be understood only. |
| 15 | `too-very` | 最 is level 2. Make 很, 真, 非常, 有点儿 the pattern, and let 最 be in the title only. Add 好吃, 好看, 好听: three words from known parts. |
| 16 | `le-done` | 以前 is level 3, 已经 and 告诉 are level 2, 吵架 is level 6. Let all four be understood only. Add 去年 and 今年. |
| 17 | `now` | Use 下雨了 for the new thing: the rain begins in this story. Add 雪 to the weather. **Adds** `le-change`. |
| 18 | `ill` | 别 is level 2. One line: 别喝酒. 感冒 and 发烧 are level 3, but this unit needs them. Let 身体 be understood only. |
| 19 | `give`, `read-message`, `write-message` | 应该 is level 3. Take it out. Say 还要什么? and 还有, and compare with 再. **Adds** `again-still`. |
| 20 | `read-story` | 第一 comes here for the first time. Teach 第 in unit 8 with the days of a plan, and let it return here. **Adds** `age-order`. |

## Japanese

**Missing:** たい, から for a reason, より, も, もう and まだ, まで, ね and よ, dates, all months but 三月, an age with さい, the family (only 母, おばあちゃん and 家族), summer and autumn, weather. **Above the level (books often place it at N4, and our level file has it in A2; the JLPT gives no official list):** the plain form (unit 13), ことができます (14), たほうがいい (19). てもいいですか (17) is on the border. **Words:** units 1 and 7 have 16, unit 8 has 15. **Look-alikes and sets:** びょういん and びよういん in unit 5, seven numbers in unit 7, six days in unit 8. **Script:** hiragana in units 1 to 4, katakana in 5 to 9 and about 92 kanji in 10 to 20 are right for the level. Eight kanji in a unit are much beside a new pattern, so ask to read them, and to write only three or four.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `desu` | Teach もう一度お願いします here as one piece. The plan waits for it until unit 5. Fill in one line of the guest book. |
| 2 | `person`, `wa`, `ka`, `tell-self` | Say a second thing with も: ハルさんもですか. Read a list of six countries, and let the learner say the right one. **Adds** `mo`. |
| 3 | `order`, `kudasai`, `to-ya`, `read-menu` | Let ビール be understood only. Read the menu of the lobby. |
| 4 | `tell-thing`, `kore-sore-are`, `no` | Add この, その, あの before a thing. Now only これ, それ, あれ are in the plan. |
| 5 | `ja-arimasen`, `repair` | びょういん and びよういん are look-alikes, and they come in one unit. Teach びょういん in unit 19, and let the pair be a joke on the culture page here. 四 and 五 from unit 7 take their place. |
| 6 | `hear-request` | いち, に, さん and ひとり, ふたり are a set of five. That is enough of one kind, so 六 and 七 come as numbers for the lockers. Let シャンプー and 大人 be understood only. |
| 7 | `buy`, `counters`, `hear-numbers` | Seven numbers, two signs for counting and the prices come at once. Move 四, 五 to unit 5 and 六, 七 to unit 6. Keep 八, 九, 十 and 百, 千, 円 here. |
| 8 | `clock`, `time`, `read-sign` | Six days come at once. Teach three with the story and find the rest on the sign. Move 日 for a date to unit 12. |
| 9 | `tell-day`, `masu`, `wo-de` | Say from when to when: 九時から五時まで. **Adds** `kara-made`. |
| 10 | `arimasu-imasu`, `position`, `tell-place`, `hear-place` | Write four sentences about the learner's own room or street. Let 亀 and 鶴 be understood only. |
| 11 | `way`, `e-ni` | Add ここ, そこ, あそこ for the way. ここ comes now in unit 17. |
| 12 | `invite`, `masen-ka`, `question-words` | Add the months as numbers with 月, and the first ten days as a list to look at. A chat needs a date, and the question いつ. |
| 13 | nothing at this level | The plain form is N4 and A2. Keep うん, ううん and two plain verbs to be heard in the chat. Make たいです the pattern: 何が食べたいですか. The story about the wrong *yes* still works. Put ね and よ at the end of short sentences: they make the talk friendly. **Adds** `tai`, `ne-yo`. |
| 14 | `likes`, `ga-suki` | ことができます is N4. できます with が is enough. Give a reason: 絵が好きですから. **Adds** `kara-reason`. |
| 15 | `i-adjectives`, `na-adjectives` | Compare two baths with より. Add あつい for the weather and さむい. **Adds** `yori`. |
| 16 | `past` | Say もう and まだ: もうはいりましたか. まだです. The broken boiler asks for it. **Adds** `mou-mada`. |
| 17 | `te-kudasai`, `te-form`, `favour` | てもいいですか is on the border. Keep it as one question. |
| 18 | `te-imasu` | Say also what lasts: 東京に住んでいます. Let 塗ります and 電気 be understood only. The five colours need two groups. |
| 19 | `ill`, `write-form` | たほうがいい is N4. Keep it as one line of the doctor to understand. |
| 20 | `read-story`, `read-message`, `write-self`, `write-message`, `hear-slow` | Teach four words for the family (父, 母, 兄, 姉) before this unit, in unit 9 or 12: the plan has only 母 and おばあちゃん. Say an age with さい. **Adds** `tell-people`. |

## Esperanto

**Missing:** *kiom* and *kiel*, dates and months, an age, a phone number, weather, clothes, the body and health, colours beyond black and white, a form. **Above A1 in our plans for other languages:** *-is* (unit 16), *-os* (17), *pli* and *plej* (15), *ke* and the indirect *ĉu* (19). All but the last can stay: each is one regular ending or word. No examination of UEA exists for A1, so this is our own choice. **Words:** units 1, 2 and 3 have 16, unit 5 has 15. **Look-alikes and sets:** *neniu, nenio, io* in unit 14, seven days in unit 8.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `estas`, `chu`, `o-a-as`, `ne` | Say the letters of the learner's own name. Add *Mi ne komprenas. Ĉu vi povas ripeti?* as fixed pieces. **Adds** `repair`. |
| 2 | `person`, `venas-el`, `in-ist-ej` | Countries: the reader builds the people from the country or the other way. Six are enough. Add a phone number and an age when the numbers are there (unit 5). |
| 3 | `order`, `accusative`, `mal`, `read-menu` | Sixteen words. Let *supo* and *ŝatus* be understood, with *Mi ŝatus* as one piece. Write *Mi ne volas* to begin *ne*. |
| 4 | `plural`, `tiu-tio`, `possessive` | Numbers 1 to 5 as a set of five. Good. |
| 5 | `tell-people`, `ge`, `numbers` | Say an age: *Mi havas dudek jarojn*. Ask *Kiom da infanoj vi havas?* **Adds** `kiom`. |
| 6 | `hear-slow`, `la` | Say with a small table when *la* stands and that there is no word for *a*. Fill in a form for a guest: name, country, address, phone. **Adds** `write-form`. |
| 7 | `agreement`, `tell-thing` | Add three colours to *blanka* and *nigra*: *ruĝa, blua, verda*. Let *kontraŭ* and *fermas* be understood only. |
| 8 | `clock`, `time`, `hear-numbers`, `read-sign` | The seven days stand in one table. Teach two, and let the learner find the others on the board. Months and the date: *la dek-kvina de julio*. **Adds** `date`. |
| 9 | `tell-day`, `habit`, `adverb-e` | Let *letero* and *poŝtejo* be understood only. |
| 10 | `place`, `tell-place`, `hear-place` | Let the learner write four sentences about their own room. |
| 11 | `way`, `direction` | *Dekstre* needs its opposite and *mal-* gives it. Add one exercise of doing what the voice says. **Adds** `hear-request`. |
| 12 | `invite`, `u` | Let *programo* and *kontenta* be understood only. |
| 13 | `likes`, `chati-char` | Weather and clothes are not in the plan. The picnic by the sea is a place for *pluvas, suno, varme, malvarme*. |
| 14 | `i`, `favour` | Let *neniu, nenio, io* be understood only: three look-alikes at once. |
| 15 | `pli-plej`, `buy` | Prices to 1,000. The plan has *kiu, kio, kie, kial* and *kies*. Add *kiel* here, so that the whole set can stand in one small table. Let *sufiĉe* be understood only. **Adds** `ki-words`. |
| 16 | `past` | This is A2 in our plans for other languages. It can stay, because it is one ending. Keep it to the third person and to *hieraŭ*. |
| 17 | `future` | The same. Do not add *se ... -os* as a pattern. |
| 18 | `il-ul-et-eg`, `ill` | The unit uses *akceptas, necesa, vendas* for the parts. Take the body and health here instead: *malsana, malsanulo, malsanulejo, dolori, kapo*. No plan unit has them now. |
| 19 | `write-message`, `read-message`, `ke` | *Ke* is good here. Let the question inside a sentence with *ĉu* be understood only. |
| 20 | `read-story`, `tell-self` | Write a card about oneself with six sentences. **Adds** `write-self`. |

## Latin

**Missing:** numbers above ten, colours, weather, clothes, the body and being ill, an age, *volō*, a fixed piece for "say it again", writing about oneself. **Above A1 in our plans for other languages:** *-ior, -issimus* (unit 15), *-bam* (16), the perfect (17). Keep them as few fixed words and leave the rules to A2. The future and the passive are not in the plan, and that is right. **Words:** units 1, 2, 3 and 6 have 16, units 8 and 14 have 15. **Look-alikes and sets:** *os* and *ōs*, *populus* and *pōpulus* (13), *ager* and *agger* (14), *equus* and *aequus* (7), seven numbers (6), six ordinals (8). **Hardest unit:** 9, with six forms of the verb and three forms of the thing. Unit 13 lost its pairs, so it has room.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `name`, `nomen-est`, `vocative`, `read-sign` | Look-alikes *mālum, malum* are the joke, so teach *mālum* and only gloss the other. Add *Nōn intellegō. Iterum, quaesō!* as fixed pieces. **Adds** `repair`. |
| 2 | `person`, `esse` | Say that *-us* and *-a* go with a man and a woman, and that a third group has *-um*. Teach *est* with a town in the learner's own life. |
| 3 | `order`, `accusative`, `cum-sine-ex`, `read-menu` | Sixteen words. Let *as* and *olīva* be understood only. *Cum, sine* and the accusative are two patterns: make the accusative the first one. |
| 4 | `hic`, `meus`, `tell-thing`, `gender` | Teach *hic* and *haec* with the stolen things, and let *hoc* wait for the *ōvum* of unit 6. Colours are not in the plan: add *albus, niger, ruber* here. |
| 5 | `tell-people`, `genitive` | Say an age: *Vīgintī annōs nātus sum* or *nāta sum*, as one piece. Let *venit* and *legit* be understood only, and take *quattuor, quīnque* in their place. |
| 6 | `buy`, `hear-numbers` | Seven numbers at once. Teach *quattuor, quīnque* in unit 5, *sex, septem* here, and *octō, novem, decem* in unit 7 with the amphorae. Show I, V, X and L, and count to one hundred by reading. **Adds** `numbers`. |
| 7 | `plural` | Let *aequus* be understood only: it stands beside *equus*. Let *stēlla* and *vīcīnus* be understood only too, and take *octō, novem, decem* in their place. *Sed* and *et* join two sentences, so let the learner say both. |
| 8 | `clock`, `time` | Six ordinals at once. Teach *prīma, tertia, sexta*, and show the others on the sundial. |
| 9 | `tell-day`, `present`, `accusative-plural` | Two patterns with six and three forms are too much for one unit. Teach the first and second person here, the third in unit 10, and give *-ōs, -ās* to unit 11. |
| 10 | `place`, `tell-place`, `hear-place` | Good for the third person of the verb. |
| 11 | `way`, `motion` | Good. Let *pharus* be understood only. |
| 12 | `invite`, `imperative` | Let the learner do what the voice says. **Adds** `hear-request`. |
| 13 | `likes`, `placet` | *ōs* and *os*, *pōpulus* and *populus* are two pairs of look-alikes. Give the pairs to the page on sounds, and teach *ōs* with the body: *caput, manus, pēs, venter*. |
| 14 | `possum` | *Ager* and *agger* are look-alikes. Take both out. Add *volō*, which the plan never teaches. |
| 15 | `comparative`, `adjectives-is` | Keep *-ior quam*. Let *-issimus* be understood only. |
| 16 | `imperfect`, `join` | This is A2 in our plans for other languages. Keep *eram, erat*, and use *-bam* with four verbs, not as a full table. |
| 17 | `perfect`, `questions` | Six verbs as fixed words are enough. The rule belongs to A2. |
| 18 | `dative`, `favour` | Fēlīx sleeps outside and is cold. He can be ill here: *Caput mihi dolet. Aeger sum.* No plan unit has it, and the doctor of unit 9 only asks about the day. **Adds** `ill`. |
| 19 | `write-message`, `read-message`, `write-wall` | The letter is long. Give it in three parts, each with one question. |
| 20 | `read-story`, `tell-self`, `hear-slow` | Eight sentences about oneself, spoken and written. **Adds** `write-self`. |

## Sindarin

This is our own first level (`f1`), not A1. **Missing:** lines of Tolkien to read, the learner's own name in the tengwar, and an exercise with the star. **Not in the plan, and it can stay so:** prices, hours of the clock, a phone number. Many words for them would come from fans and not from Tolkien. **Above a first level:** the past in unit 18 is much, but the story needs it. **Look-alikes and sets:** fourteen colours and sizes (8), ten numbers (17), fourteen words for the family (5), *neledh* and *neder* (17), *avo* and *avon* (14). **Stars:** many words of the plan have a star. The learner must see which ones, in the table of words and not only at the end of the book.

| Unit | The plan covers | Add or change |
| --- | --- | --- |
| 1 | `greet`, `no-is`, `order-o`, `order`, `hear-short` | Good. Write the learner's own name in the tengwar as soon as its signs are known. |
| 2 | `ask-name`, `im-le`, `no`, `read-card` | Fourteen words. Five are starred, so say that in the table. |
| 3 | `ask-give`, `anno`, `lenition` | Good. |
| 4 | `i` | Two sets of things in the room, seven and seven. Good. |
| 5 | `tell-family`, `of` | Fourteen words for the family stand together. Teach seven, and let the family tree show the others. |
| 6 | review | Let the learner answer with *baw* and *avo*. |
| 7 | `plural` | Teach three ways to change the vowels, not all. Let the others be looked up. |
| 8 | `describe`, `tell-thing` | Fourteen colours and sizes at once is the largest breach of the plan. Teach four colours and three sizes here, three colours in unit 9 and the rest in unit 16 with the coats. **Adds** `write-star`. |
| 9 | `verb-n-l` | Thirteen verbs, all in the form for I. Teach seven, and give the others to unit 11. |
| 10 | `place`, `read-tengwar` | Good. |
| 11 | `tell-way`, `na-o` | Good. |
| 12 | review | The unit has *noro*, so it is a place for a short line of Tolkien: the call to the horse, *noro lim*. **Adds** `read-tolkien`. |
| 13 | `questions`, `question-words` | Good. |
| 14 | `not`, `refuse` | *Avon, avo, athon* are look-alikes. Teach *avo* here, and *athon, avon* in unit 19. |
| 15 | `order-thing` | Good. Twelve words are enough. |
| 16 | `my-your` | *Dîn* silence of unit 12 and *dîn* his are look-alikes. Say it on the page. |
| 17 | `numbers` | Ten numbers at once. Teach one to four in unit 7 with *mellyn* and five to seven in unit 11, and keep three here. *Neledh* and *neder* are look-alikes, so keep them apart. |
| 18 | `past`, `tell-past` | Good. Two of the old forms are enough. |
| 19 | `join`, `wish`, `read-story` | The letter is long. Give a line of help for each part. |
| 20 | `tell-self`, `write-note` | The verse, the note and the names in the tengwar. **Adds** `write-name`. |

## What to do first

1. Move numbers, days and colours out of the units where they stand as a full set. This touches units 5 to 8 in most plans, so do it before anybody writes them.
2. Put the missing patterns into the plans, as the tables say.
3. Take the words that only the story needs out of the lists.
4. Write `covers` into units 1 to 3, and let the program count again.
