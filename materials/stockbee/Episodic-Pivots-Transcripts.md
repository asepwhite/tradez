# Stockbee — Episodic Pivots (EP): Full Video Transcripts

Transcripts of the five Stockbee "Episodic Pivot" videos in this folder, with screenshots of the
charts and screens referenced by the speaker.

**Source files** (all in this directory):

| # | Video | Length |
|---|-------|--------|
| 1 | `How to find Episodic Pivots.mp4` | 2:27 |
| 2 | `How to research good Episodic Pivot.mp4` | 9:44 |
| 3 | `What makes Episodic Pivots more explosive.mp4` | 7:22 |
| 4 | `How to enter Episodic Pivots.mp4` | 13:51 |
| 5 | `Episodic Pivots Delayed Entry.mp4` | 4:05 |

**How this was produced:** audio extracted with `ffmpeg`, transcribed locally with
`whisper.cpp` (medium.en model). Screenshots are frames pulled at the timestamps where the
speaker is pointing at something on screen; they live in `screenshots/`.

**A note on accuracy:** speech-to-text mangled a number of tickers and trading terms. Where the
on-screen chart or the video's own burned-in subtitles made the intended word unambiguous, it has
been corrected — e.g. the model heard "NFS" / "enough is" throughout video 2, but every chart on
screen reads **ENPH** (Enphase Energy). Other corrections: *stop* (not "stock") for stop-loss,
*shakeout* (not "check out"), *Carvana* (not "car one"), *MU* (not "MOVE"), *ASPN*,
*TMDX*, *Compustat*, *Discord*, *parlance*. Timestamps are from the transcription and are
accurate to a second or two.

The videos are ordered below by workflow rather than by filename: find → research → assess →
enter → delayed entry.

---

## Table of contents

1. [How to find Episodic Pivots](#1-how-to-find-episodic-pivots)
2. [How to research a good Episodic Pivot](#2-how-to-research-a-good-episodic-pivot)
3. [What makes Episodic Pivots more explosive](#3-what-makes-episodic-pivots-more-explosive)
4. [How to enter Episodic Pivots](#4-how-to-enter-episodic-pivots)
5. [Episodic Pivots — delayed entry](#5-episodic-pivots--delayed-entry)
6. [Consolidated method summary](#consolidated-method-summary)

---

## 1. How to find Episodic Pivots

**File:** `How to find Episodic Pivots.mp4` · **Length:** 2:27

### Key points

- EP is a **catalyst-based** setup, not a chart pattern. It will never show up on a breakout scan.
- 95% of the work happens **before the open** (pre-market) or **after the close** (post-market).
- The workflow: scan for pre-market gappers → for each one, identify the catalyst → check float,
  fund ownership, projected growth, neglect → decide which one is *the* trade.
- The chart pattern is the least important input.

### Transcript

**[00:00]** Episodic pivot is a catalyst-based setup, and in order to find an episodic pivot — it is
not a chart pattern, it is not something which you see on a breakout scan and then go into it,
right. And the work for finding an EP starts before the market opens.

**[00:18]** So these are stocks which you see are up in pre-market, right. By now you should have
looked at what is the catalyst for them, what is the reason why they are up — basically what is
the mutual fund ownership, what are their projected growth rate, what is the neglect on them, all
the factors which you look for in an EP.

**[00:38]** These are the stocks which had earnings last night or today or yesterday, and they are
up or down based on earnings. So the work for EP starts before the market opens, or in the
after-hours.

**[00:50]** There is a lot of misconception about EP floating around. People send me charts saying
"is it EP, that is EP, that is EP." Most of the things which I see bandied about EP are
misconceptions or wrong information. If you want to become good at trading EP, all your work needs
to be done before the market opens.

**[01:12]** You need to be really on top of the stocks. You need to have scans which look for which
stocks are up pre-market — like if you have something like TC2000, then I have a scan where I know
which stocks are pre-market up or down a lot.

![Pre-market gainers scan in TC2000 — multiple windows: "Stocks With the…", "Up 3% or More with Earnings", "Flipped: Up 3% or more…", and "Biggest Gainers (%)" sorted by percentage change](screenshots/find-01-premarket-scan.jpg)

*The multi-window TC2000 layout he runs before the open. The right-hand panes are ranked
pre-market gainers; the left panes are strategy/alert scans time-stamped 8:55–8:57 AM.*

**[01:28]** …and then each one of them you start looking at, see what is the catalyst. And then
based on that you decide which one is the one — like today, say EEIQ is gapping up like 143%. So
what is the catalyst? What happens to this kind of stock with catalyst? And what is the theme
which is working? All those things — if you can do the preparatory work, and if you do the way of
finding it in pre-market, then you will profit from EP.

![EEIQ (EpicQuest Education Group International Limited) pre-market chart, showing +146.30% at the top of the gainers list](screenshots/find-02-eeiq.jpg)

*EEIQ at the top of the pre-market list (+146.30%), with its intraday/pre-market chart open
alongside the ranked watchlist.*

![IINN (Inspira Technologies OXY B.H.N.) chart, +18.40% on the same pre-market gainers list](screenshots/find-03-iinn.jpg)

*Second name from the same list — IINN — pulled up for the same catalyst check.*

**[02:00]** Please understand the EP setup: if you want to be trading EP, all the work — 95% of the
work for trading an EP — needs to be done in either pre-market or post-market, because it is a
catalyst which is important. The chart pattern is the least important thing for it. You want to be
in a stock which has a catalyst and a reason to go up.

---

## 2. How to research a good Episodic Pivot

**File:** `How to research good Episodic Pivot.mp4` · **Length:** 9:44
**Case study:** ENPH (Enphase Energy), 26 July 2022 earnings

### Key points

The research stack he walks through, in order:

1. **The Fly / free news sites** — get the earnings headline and the after-hours reaction.
2. **Zacks** (free) — earnings-surprise table for the day.
3. **Earnings Whisper** — EPS surprise %, growth rate, revenue surprise %, revenue growth %.
4. **MarketSmith** — sales/earnings growth trend, profitability, number of funds owning it.
5. **Fidelity → Compustat Company Research** — long sales history, margins, peer-group relative
   strength.
6. **Analyst price-target raises** — how many, and how big relative to where the stock trades.

Plus the structural filter: a stock that has been **going sideways / not rallying into** earnings,
that then gets a game-changing catalyst, is the one that moves. High fund ownership caps the
upside; low capitalisation and neglect uncap it.

### Transcript

**[00:00]** Episodic pivots are the turning points on a stock which can lead to a big rally. One of
the stocks which had an episodic pivot kind of action today is ENPH.

**[00:13]** Earnings season is a very good time to find these kinds of stocks, and today morning —
or yesterday night — is when the earnings came in on ENPH, and it was one of the stocks which I
found and entered today. So here is a brief case study on ENPH as to why I selected ENPH and why it
might have the potential to make a big move.

**[00:36]** So if you look at ENPH today, it was up around 17%, right. It gapped up and then it kept
going up, and it closed around 17% up for the day.

![ENPH daily chart in TC2000 with the EP day marked, annotated "EOD on EP day"](screenshots/research-01-enph-ep-day.jpg)

*ENPH on the episodic-pivot day. The annotation "EOD on EP day" marks the close he is describing.*

**[00:51]** But how can you find these kinds of stocks — and it has a potential to make a bigger move
for a couple of months, quarters, or even more? How can you find stocks like this based on their
earnings? In order to find them, what you have to do is focus on earnings which are essentially
**big game-changing earnings**.

**[01:22]** So this is my total case study which I wrote for my site. And see, this is the end of the
day — it's an episodic pivot basically. Now this is how midday this looked, somewhere around the
afternoon period; this is how the stock looked.

**[01:38]** And if you look at the longer-term weekly chart, you'll see that almost since 2021, for
two years, the stock has been in a longer-term consolidation, and it has today broken out. This is
not end of day — it actually closed end of day at around 254 or 255.

**[02:01]** So this is what tells you that the stock was not really rallying into this kind of
earnings, or it was going sideways for a long period of time. **Especially if a stock has been
going sideways and if there is a good game-changing catalyst, then it can make a big move.**

**[02:20]** Now how can one find stocks like this? This is the starting point. This is what happened
on ENPH, and this was yesterday. Yesterday after the market closed, ENPH announced earnings, right,
and it had earnings which is 1.07 — consensus was 84 cents. So the earnings was much better than
the market expected.

![The Fly — after-hours movers, showing "Enphase Energy sees Q3 revenue $590M-$630M, consensus $544.79M" and "Enphase Energy reports Q2 EPS $1.07, consensus $0.84"](screenshots/research-02-thefly-earnings.jpg)

*The Fly's after-hours movers feed — the raw headline he starts from: Q2 EPS $1.07 vs $0.84
consensus, and Q3 revenue guidance of $590–630M vs $544.79M consensus.*

**[02:40]** And as a result of that, you would see that — these are all free, many of these are free
sites. You can get the basic information about earnings on The Fly without being a member.

**[02:54]** Zacks, which is a free site — you will see that companies which come out with earnings
and which have earnings surprise, they have a table. So ENPH was one of the stocks which had that.
And also you have to see a **positive reaction in after-hours** itself; it reacted positively to
that kind of earnings, right.

![Zacks earnings-release table for 26-Jul-2022, listing symbols with reported vs estimate EPS and surprise percentages](screenshots/research-03-zacks-calendar.jpg)

*The free Zacks earnings-releases table for the day, with the surprise column he scans down.*

**[03:10]** This is Earnings Whisper — again, you will see that it has 17% EPS surprise, the growth
rate was 154.8%, the revenue surprise was 5.2%, and the revenue growth is 67%, right.

![Earnings Details summary panel for Enphase Energy showing EPS results $1.07 vs $0.84 and growth dials](screenshots/research-04-zacks-details.jpg)

*The earnings-details view: reported vs consensus EPS on the left, growth gauges on the right.*

**[03:32]** So from here, then I went and looked at the details of it in **MarketSmith**. And if you
see, the stock has been growing very rapidly. Stocks which can grow sales at these kinds of figures
tend to make bigger moves, right. And it's not only growing sales, it is also profitable, which
you can see here. And it's highly owned.

![MarketSmith / Compustat-style company research page for Enphase Energy — fundamentals table on the left, long-term price and relative-strength chart on the right](screenshots/research-05-company-research.jpg)

*The company-research page: quarterly EPS and sales history down the left, price with relative
strength and volume on the right.*

**[03:55]** So when it is owned by so many funds, typically these kinds of stocks are not the kind of
stocks which can make really rapid rise. Like some of the EPs can be such that they can make 250,
300% move in a very short period of time. ENPH is unlikely to, because there are already 1,700
funds which own it. But it's an institutional-quality, good-quality stock basically, right.

**[04:21]** And then if you'll see, its profit has been trending up — profit has been trending up. So
that's where I do my analysis.

**[04:33]** Then if you have Fidelity — in Fidelity you can do much greater analysis. So if you go to
Fidelity, you can look at a **Compustat Company Research**. And if you go through this research you
will see that it has everything: it has a sales history from 2014. As you can see, sales has been
consistently, quarter after quarter, going up. So that's a good sign.

![Compustat Company Research PDF for Enphase Energy — price performance, key statistics, business description, peer comparison and margin charts](screenshots/research-06-compustat-pdf.jpg)

*The Compustat Company Research report available through Fidelity — price performance, key
statistics, business description and, further in, peer comparison and margin history.*

**[04:56]** And you can do all the analysis which you want. If you want to see other things like
margin ratios or whatever — I don't really spend too much time going into that level of granular
detail, but I do want to know if this stock has some sort of positive sales growth, and that
nothing stands out as a negative.

**[05:12]** Profit margins, if they're going up, that is good. Typically you want to see good profit
margins, operating margins. So if there are any rising margins, then it's a much better thing. And
you can go into as much detail as you want on this particular thing.

**[05:29]** This is important: **relative to its peer group the stock is outperforming
substantially** — all other stocks in this industry are not doing as well. So that's another point.

**[05:40]** So based on this, before the market opened itself, ENPH was one of the stocks which we
identified as a possible EP.

**[05:48]** Another thing which we look for is **how many analysts have raised their price target**.
So ENPH today morning had nine analysts raising their price target. So if you see here: Enphase
Energy price target raised to 271 from 213; 275 from 255. And that's a substantial increase
considering where the stock was trading, right — it's trading at around 255, and there are…
around 50 dollars more kind of price-target raises. So some of these price-target raises were
really good.

![The Fly — a list of Enphase Energy analyst price-target raises: to $271 from $213 at Craig-Hallum, $279 from $235 at Needham, $217 from $171 at B. Riley, $278 from $243 at Cowen, $260 from $256 at Susquehanna, $281 from $247 at JPMorgan, $250 from $241 at BMO Capital, $200 from $235 at Piper Sandler](screenshots/research-07-analyst-upgrades.jpg)

*Nine analyst price-target raises on the morning of the EP — the confirmation signal he counts.*

**[06:29]** So all factors were lined up for a stock like this to make an explosive move before the
market opens, right. So based on this, this is the kind of stock which you can find if you go
through all these kinds of information and analyse and find a stock.

**[06:42]** And during the earning season — every earning season the market finds new ideas like
this. And when the market finds new ideas like this, what happens is those stocks can make big
moves… if they are very well-known stocks and already established stocks. Like this is not a new
stock, it's been around for… it's already rallied close to around 1,800 — 18, 19 thousand percent.
So it's already a well-known stock, but it is still holding up very well, so this can still make a
move.

**[07:15]** **But if you have a stock which is very unknown and it has a very small capitalisation,
and it comes in and meets all these kinds of criteria — in those cases those stocks can really
make really explosive moves in a short period of time.**

**[07:27]** Like, example in the last two years, one of them was **Fastly**. So here it had good
earnings growth and everything; it made 250% in just two months, right.

![FSLY (Fastly) daily chart annotated "250% in 2 months" and "EP Sales growth / 18 million shares"](screenshots/research-08-fsly-250pct.jpg)

*Fastly — his annotation records the two variables that mattered: the sales-growth catalyst and an
18-million-share float.*

**[07:45]** Or, like say if you look at **GRWG** — so here in five days it made 131%. And you could
have found GRWG using the same kind of analysis which I did. And from there it went up around 300,
400, or even more — like 500%.

![GRWG (GrowGeneration Corp) daily chart annotated "131% in 5 days", "EP Earning", "15M"](screenshots/research-09-grwg-131pct.jpg)

*GrowGeneration — 131% in five days off an earnings EP, with a 15-million-share float noted.*

**[08:04]** Or if you look at **Farfetch (FTCH)** — from earnings it went up almost 700, 800%. So if
they are smaller stocks, capitalisation is lower, then they can make those kinds of moves.

**[08:16]** So one of the ways, if you want to find big movers, is by using a methodology called
episodic pivot, and systematically every day night looking for these earnings and finding these
candidates which have all the factors: very high sales growth, very high earnings growth,
consistent earnings growth / sales growth, and **a neglect** — that means they are not really
rallying, or they have a long base from which they break out.

**[08:47]** And if they break out with good volume — in the case of ENPH today there's very good
volume, and it is breaking out today with substantial volume; 1.8 million shares have been traded.
So as a result of this, if you see 1.8 million shares traded on ENPH, the stock has the potential
to at least make a move for a couple of months or a couple of quarters, also based on earnings.

**[09:12]** If you are interested in finding money using earnings, then I highly recommend spend
time developing a thorough framework for every day looking at stocks which are non-summaries [sic];
isolate the stocks which are something which is a game-changing earnings, a lot of analysts raising
their price target, the stock reacts positively — and then those are the stocks which can
potentially make big moves. And that can change the trajectory of your trading.

---

## 3. What makes Episodic Pivots more explosive

**File:** `What makes Episodic Pivots more explosive.mp4` · **Length:** 7:22
**Case study:** PI (Impinj), +28.65% on earnings

### Key points — the explosiveness checklist

| Factor | What you want |
|---|---|
| **Price action into earnings** | Sideways / not rallying for the prior 2–3 months |
| **Float** | Small (PI: ~17.7M shares). Mega-caps can't move like this |
| **Short interest** | High — 5+ days to cover; PI had ~10 days. Shorts are forced to cover |
| **Fund ownership** | **Low** — funds then have to chase. PI: 318 funds |
| **Volume before the catalyst** | Very low |
| **News flow before the catalyst** | Very little — neglect |
| **Analyst price-target raises** | 3+ on the day, and the more the better |
| **Size of the surprise** | Guidance far above consensus — PI guided 72–77c vs 19c |

The last one is the engine: *analyst upgrades* and *analyst price-target raises* are different
things. Targets get raised when there is genuinely new, game-changing information.

### Transcript

**[00:00]** What makes an episodic pivot more explosive? Episodic pivots can be very explosive if
there are certain circumstances present for this particular stock.

**[00:14]** Yesterday there was a stock which made a big move, and that was **PI, which is Impinj**.
And as you can see, it made a move of 28.65%, and the catalyst for this particular move was
earnings.

![PI (Impinj) daily chart in TC2000, showing the large earnings gap at the right edge marked "E"](screenshots/explosive-01-pi-chart.jpg)

*Impinj on the EP day — the gap at the right edge is the 28.65% earnings move.*

**[00:30]** Now if you see what made it so explosive — there are a couple of reasons why it became so
explosive. One was the **price action prior to the earnings**. Price action prior to the earnings:
the stock was just going sideways. It wasn't really rallying strongly for the last two or three
months into this particular earnings.

**[00:56]** So if you look at the last two or three months, the stock was up around 10% or 15%, 18%,
so that wasn't [much], right. And if you see just before earnings, this is how it looked. So it
wasn't rallying strongly into earnings, right — that's one factor.

**[01:11]** The second factor which makes it more explosive is if you see the **float** — float is
very small, 17.7 million shares. Now, as against that, when you see stocks like Google or Microsoft
or Amazon, they have such a large float that they cannot make these kinds of explosive moves in a
short period of time. So float is very important.

**[01:35]** In addition to this, this particular stock had a **high short interest**. So if you see
here, the short interest on this stock is now showing 8.7 days, but yesterday, if you looked at the
short interest — because short interest is dynamic — was 10 days.

![MarketSurge page for Impinj showing "Short Interest 8.7 days +10%", Market Capitalization $4230.5 Million, Shares in Float 22.3 Million, Shares Outstanding 27.2 Million, and 318 funds](screenshots/explosive-02-pi-fundamentals.jpg)

*The MarketSurge fundamentals page for Impinj. Note the short-interest line at top left
(8.7 days, +10%), the float, and — in the ownership block — the fund count.*

**[01:51]** So 10 days of short interest is there on this stock. The 10 days of short interest makes
it more explosive because **those shorts are forced to cover on any good news**.

**[02:02]** In addition to that, if you see the number of mutual funds holding these stocks was not
very high — 318 mutual funds is not very high. Many of the stocks which make good episodic pivots
have **very low fund ownership**. When the catalyst shows up, the lower fund ownership is the reason
why it goes up explosively, as funds try and get into that particular stock.

**[02:28]** The other additional factor which was important, which made this stock go up very
aggressively or very rapidly, was basically if you look at the **analyst price-target raises**.

**[02:50]** On this stock you had five analyst price-target raises yesterday. Now, **there is a
difference between an analyst upgrade and an analyst price-target raise.** Analysts raise price
targets when there is new information. Whenever new information which is game-changing, or new
information which is likely to make the stock price go up or go down, is when analysts make changes
to their price [targets].

![The Fly — Impinj price-target raises: to $109 from $115 at Lake Street, to $150 from $118 at Roth MKM, to $150 from $110 at Susquehanna, to $109 from $145 at Craig-Hallum](screenshots/explosive-03-pi-target-raises.jpg)

*The five analyst price-target raises on Impinj that he counts as fuel for the move.*

**[03:16]** Now in this case of Impinj, there are five-plus analysts which increased the price
target, and that price-target increase was substantial compared to where the stock was trading.
Before this particular earnings the stock was trading at around 137 or 127, and basically they
increased their target to 150, 160.

**[03:40]** And that was one of the reasons which adds more fuel, because **the retail traders may
not be paying attention to analyst price-target raises, but the traditional players do**.

**[03:54]** And in addition to that, the amount of surprise — if you look at the news, it had 72 to
77 cents versus consensus of 19 cents. The analysts were expecting 19 cents next quarter, while it
is guiding for 72 to 77 cents, which is four times higher, or three to four times higher.

![The Fly after-hours movers for Impinj: "Impinj sees Q2 adjusted EPS 72c-77c, consensus 19c" and "Impinj reports Q1 adjusted EPS 21c, consensus 11c", with revenue guidance $96M-$99M vs consensus $78M](screenshots/explosive-04-guidance-news.jpg)

*The guidance that drove it: 72–77c vs 19c consensus on EPS, and $96–99M vs $78M on revenue.*

**[04:26]** Similarly, the analysts are projecting 78 million [revenue], and 96 million to 99 million
was their guidance. So **guidance was the main story** in this particular case.

**[04:47]** The revenue was 96 to 99 million as against 78 million the analysts were expecting. So
this came as a surprise to the market. **When the information comes in as a surprise to the market,
the market reacts very violently, or the market reacts and tries to price in this new
information** — and as a result of this, this particular stock on the first day itself made such a
big move.

**[05:15]** I wasn't expecting that it would make such a big move on the first day itself. But that
is what happens when those factors are present — that is when you get these explosive EPs.

**[05:28]** Like when you have these kinds of situations — [Impinj] was one where you had a lot of
neglect, and people were looking at it for a long period; it was neglected, and that is why it made
a big move. Similarly, whenever there is a stock which has neglect and then it has a catalyst which
is a really big catalyst, that is when they make big moves.

**[05:51]** So if you want to find these kinds of moves like PI, what you have to do is you have to
look at what stocks are showing up in your scans in pre-market, which stocks are going up — **but
just don't look at their earnings and sales.**

![POWL (Powell Industries) daily chart with the EP annotated "EP 999/53"](screenshots/explosive-05-powl.jpg)

*Another example of the same profile — Powell Industries, with the episodic pivot marked on the
chart.*

**[06:11]** You have to look at **congruence of factors**. You look at multiple factors, and the most
important factor which will determine explosivity is **high short interest**. Short interest above
five days — and the higher the short interest, the more explosive the move is likely to be.

**[06:29]** **Lower the float**, the more explosive the move is likely to be. **Lower the fund
ownership**, the more explosive the move is likely to be. **Lower the volume before** — if the daily
volume is very low, there is very little volume in that stock before the catalyst comes in, that is
likely to make a big move.

**[06:49]** **If there is very little news flow on a stock**, that is also good, because then it is
likely to lead to a big move.

**[06:58]** And if three-plus analysts raise their price target — and the more analysts raise their
price target, the better it is — then that is going to lead to explosiveness.

**[07:08]** So you need to create a watchlist, you need to create a **checklist** of these kinds of
criteria if you are looking for an explosive episodic pivot trade.

---

## 4. How to enter Episodic Pivots

**File:** `How to enter Episodic Pivots.mp4` · **Length:** 13:51

### Key points — four entry methods

| Method | When to use it | Trade-off |
|---|---|---|
| **OPG / market-on-open order** | Very high conviction only; small or no gap | Guaranteed the opening price, but you eat the whole opening shakeout |
| **Delayed entry (~1 min)** | His default. Let the shakeout play out, enter as it recovers | Slightly worse price than the low, far better than the open |
| **Intraday / lower time frame** (1s, 5s, 1m, 5m) | Day traders; opening-range breakout, shakeout buy, exhaustion | Requires day-trading skill |
| **Pre-market / after-hours, on the earnings print** | Large liquid stocks only. He no longer uses it | Best entry, but needs speed, a good platform, and limit orders only |

Other points:

- **The best EPs are the ones that don't gap much** — those are the ones nobody is watching.
- Your entry determines your stop, your size, *and* your profitability.
- OPG orders must be in before **9:28** and cannot be changed after.
- Before choosing a method, **go back and look at the last 2–4 earnings reactions** for that
  specific stock to see whether it habitually shakes out.
- **Capitalisation changes the behaviour.** Below ~$10B → explosive, enter on the day.
  Above ~$20B → slow, pulls back, gives you a better delayed-reaction entry.
- If you keep getting shaken out: **cut size and widen the stop.** EPs typically need 8–10%.
- He notes his criteria are stringent — in a whole earnings season he had only two stocks meet
  them, while others call any earnings gap an EP and find five or ten a day.

### Transcript

**[00:00]** How to enter an episodic pivot? Once you determine that this particular stock has a good
catalyst, then it becomes important how you design your entry into that particular opportunity, so
that you can get in with the lowest possible **stop**.

**[00:16]** Many episodic pivot kind of candidates are going to be gapping up. Not all of them gap
up — in fact, **the best ones are the ones which don't gap up much**, because then it gives you the
best opportunity. Those are the ones which are not typically on everybody's radar, they are not
very popular. But a lot of times these stocks gap up.

**[00:40]** So your entry is going to determine what is going to be your stop, it is going to
determine what kind of sizing you can do, and it is also going to determine what is your
profitability — because **if you get a good entry then on the first day itself you make so much
profit that the trade is likely to be always profitable**, unless it gaps down after that.

**[01:04]** So in order to do this there are multiple strategies which you can look at. Only one
approach to entering is not necessarily the best approach.

#### Method 1 — OPG (opening price guarantee) order

**[01:12]** One of the ways in which you can enter an episodic pivot is by what is called an **OPG
order, or opening price guarantee order**. It is also called a **market-on-open order**.

**[01:28]** In this particular kind of order what happens is, you put the order before the market
opens. **You have to put this order before 9:28, and you cannot change the order after 9:28.** So
this is the order where you have to specify that this order needs to be executed at the open. Many
brokers offer this kind of order — in fact almost all the brokers offer this kind of order.

**[02:04]** So what happens in that case is your order is already in the market, and as soon as the
stock opens you are guaranteed the price at which the stock opens.

**[02:16]** Now **the problem with OPG orders** can be that once you get filled, the stock can drop
down — because many of these stocks which have a catalyst, while there are buyers who are attracted
to it, there are also **sellers** who are attracted, because they already have a position in the
stock, or they bought it in anticipation of good earnings and when it goes up they sell. Or there
is selling for multiple reasons — there is selling at the open, it can be fund selling. So as a
result of this you can get a **shakeout**.

**[02:46]** So OPG order is one of the orders which I use **rarely**, when I have a very, very high
conviction trade, where I have looked at the episodic pivot and I am very convinced that this is
going to go up 100, 200, 300% and I need to get in. So in that particular case I would definitely
use an OPG order.

**[03:08]** And this OPG kind of order **works better if you have a smaller gap or no gap** kind of
situation, which tends to happen in stocks which are not necessarily on everybody's radar. There
are stocks which are on everybody's radar — like yesterday **Carvana** was on everybody's radar —
and that's why entering some of the things which are very popular is not the best strategy.

#### Method 2 — delayed entry (his default)

**[03:32]** Now, OPG is one of the ways in which you can enter, but because there are these drops
which happen after the open many times which can shake you out and then the stock rallies back, one
of the techniques which I use is **delay the entry by a minute or a minute and a half**.

**[03:52]** Because most of the time **the shakeout happens very quickly — it happens in the first
30 seconds or 60, 50 seconds** — and the stock starts recovering. So as soon as the market opens and
I see that it goes down a little bit and it starts recovering, is when I put in my order.

**[04:08]** I am not necessarily going on the lower time frame to look at this, but I just allow it a
gap, or a time lag, of a little bit.

**[04:20]** I will show you this on an entry on this particular stock, **TMDX**. Now if you see TMDX
at earnings, right — and what factor is going to determine whether there is going to be OPG or
delayed entry kind of a thing is also **look at the past reactions to earnings**.

![TMDX (TransMedics Group) daily chart with previous earnings dates marked "E", showing shakeouts on prior earnings reactions](screenshots/enter-01-tmdx-past-earnings.jpg)

*TMDX with prior earnings marked on the chart. The point of the exercise: this stock has a history
of shaking out at the open even when the earnings were good.*

**[04:32]** So here, in this past earnings where the earnings were still good, you had a shakeout. So
that was something which was working on my mind. Here, this was the earnings and this is how the
stock had behaved on that earnings. And previously also, if you see earnings, there were shakeouts
in this particular stock.

**[04:52]** So I was expecting there will be some sort of shakeout in this particular stock, so **I
waited for the shakeout to play itself out**. As soon as the shakeout was played out and the stock
started recovering, is when I got an entry into this.

**[05:08]** Now similarly, yesterday there was a stock which I entered, and I entered after the
shakeout — basically here, **ASPN**. Now ASPN — whenever I am looking at an EP, I always **go back
and look at the last 2, 3, 4 earnings** and see how it did during those earnings.

![ASPN (Aspen Aerogels) daily chart with earnings marked "E" at several points, including the most recent EP](screenshots/enter-02-aspn.jpg)

*ASPN, checked the same way — prior earnings reactions marked, to judge whether to expect a
shakeout at the open.*

**[05:35]** So if you see ASPN, right — at ASPN earnings there was a little bit of a shakeout here;
there was not much of a shakeout, or there was no shakeout at all. And you go back and keep looking
at it to see how it behaves on the opening print.

**[05:52]** And as a result of that, I also entered this in the first one minute — I entered, but
**after the shakeout was complete**. So this is a delayed kind of entry where you are doing an entry
not immediately, not using OPG as a strategy, but still — in most of these entries I still try and
do it **in the first one minute**. The TMDX entry was also put in the first one minute; ASPN was
still in the first one minute.

#### Method 3 — intraday / lower time frame

**[06:24]** Now there is another way in which you can enter an episodic pivot, and that is by going
into a **lower time frame**. You can go into a 1-second, 5-second chart, or 1-minute, 5-minute
chart, and enter based on that kind of chart.

**[06:40]** Which is a very popular method which is being used by many Stockbee members — but they
are not necessarily looking at trading EP as a multi-day swing, they are looking at trading EP as a
**day trader**. So in their case they are primarily day traders; because they are primarily day
traders they are used to doing these things on a lower time frame.

**[07:00]** So they go on a lower time frame and they will buy on a shakeout, or they will buy on an
**opening-range breakout**, or they will buy on some sort of **exhaustion** if there is selling which
comes in. But intraday entry is another technique which you can use.

#### Method 4 — pre-market / after-hours entry

**[07:16]** The other technique which I used to use earlier but which I no more use is to **enter in
the pre-market as soon as the earnings come in**.

**[07:24]** Now this is a very effective technique for **larger stocks**. Like yesterday I was
watching Apple, and as soon as the earnings came in there were a bunch of people who entered it, and
those who entered it are in a better position because their entry is very good. Somebody who is
trying to enter today on a gap is going to get a poor entry, and most of the time the profit is
realised by these people who enter early, on the same day, on some of these larger stocks.

**[07:52]** But that kind of after-hours entry **works best on stocks which are very liquid**, and
they are not necessarily EP kind of candidates — because for me, **EP is something which should be
capable of making a 50%-plus move**.

#### On the dilution of the term "EP"

**[08:08]** But in the common parlance — because EP as a strategy has become more popular on Twitter
and everywhere in the trading world — traders call **any earnings breakout** an EP. While **I have a
stringent criteria**: in this entire earnings season I just had **two stocks** meeting my criteria,
and I entered both of them.

**[08:24]** But when I see on Twitter, or when I see in other **Discord** groups and things like that,
people find 5 EPs in a day or 10 EPs in a day. So their criteria for defining EPs is really very
broad — they are looking for any earnings gap as an EP.

**[08:44]** So as a result of that, the **early entry becomes much more critical for them**, because
in their case they are trying to enter in pre-market, because many of these people truly are trading
these things as a day trader, or trading this as a one-day phenomenon.

**[09:00]** Now in order to get a pre-market entry you need to know which stocks are coming out with
earnings, and this is only possible on larger stocks, because these unknown smaller stocks'
earnings are not necessarily so followed.

**[09:20]** But **can you enter it in pre-market?** Yes. If you are going to be entering it in
pre-market, again you have to look at whether it is fading or not fading, whether it is attracting
buyers. And the speed at which you have to enter in pre-market is something which is a **skill** —
I think beginner traders will have a lot of problems trying to do it.

**[09:40]** Most of the people who do this in pre-market are **skilled day traders**. They do this for
a living day in and day out, and they have the platforms which allow them to get into pre-market
quickly and get out quickly.

**[09:52]** If you are using a normal brokerage platform, **in pre-market you can only use limit
orders**, and your **stops don't really work the same way** as what they work in the regular market.
So those are all the complexities of this particular setup.

#### Improving your entry: be more selective

**[10:12]** Now if you want to improve your entry on EP, I would say the better way to do this is to
**research your EP and only enter those which are really, really significant**. Like to me, ASPN was
something which had earnings which were really good, or TMDX had [good] earnings.

**[10:32]** A lot of other stocks are going to go up on earnings, but they are just going to have one
or two days of earnings [move]. Or if they are large stocks and they have good earnings — like say
Apple has good earnings by large-stock definition — but **I don't need to enter Apple at the open,
or I don't need to even enter Apple today to make money from Apple**.

#### Capitalisation changes everything

**[10:56]** If it is a slow-moving stock, in that case I use **delayed entry or delayed-reaction
entry**. Example of that I can show you on a stock called **MU**, which is a large stock — huge
stock, capitalisation is 121 billion. The earnings was good, but I didn't enter on the earnings
day. And there was a shakeout, and after that, when it started going up on this day, I entered.

![MU (Micron Technology) daily chart with the earnings day marked and a later entry point annotated](screenshots/enter-03-mu-delayed.jpg)

*MU — a $121B stock. He skips the earnings-day open entirely and enters on the delayed reaction
once the shakeout resolves.*

**[11:28]** Now obviously these are stocks which are not going to make big moves in that sense of the
word. Similarly if you see **Google** — Google had good earnings, but if you bought it on earnings
you got shaken out, and now this is the **delayed-reaction kind of entry**.

![GOOGL daily chart with the earnings day marked and the delayed-reaction entry annotated](screenshots/enter-04-googl-delayed.jpg)

*GOOGL — same pattern: the earnings-day buyer gets shaken out; the delayed-reaction entry works.*

**[11:40]** So on a larger stock — capitalisation about 20 billion, 30 billion, 40 billion — anything
above 20 billion typically **acts differently** from stocks which have very low capitalisation.

**[11:56]** If you see stocks like ASPN or TMDX, one of the reasons why they make explosive moves is
**ASPN's capitalisation is only 1 billion**, and if you look at **TMDX, capitalisation is 3.8
billion**.

**[12:12]** So these stocks which have **capitalisation below 10 billion, you need to treat them
differently** from the stocks which are larger in capitalisation. The larger-capitalisation stocks
move very slowly, or they tend to have **pullbacks after their event** and offer you a better entry
as a delayed-reaction entry.

#### Summary

**[12:32]** **There is no one way to enter on any EP.** You have to look at the totality of the
picture. You have to look at: is the catalyst really so explosive? If I find a stock which has a
catalyst which is likely to make a 300, 400, 500% move, then I want to be in it, and then I will do
an OPG order — in that case I don't care, because I am very convinced that this is going to work.

**[13:00]** The other thing is, if you are having problems and you are getting shaken out, is to
**drop the size**. If you take a smaller size you can use a **wider stop**. Most of the EP kind of
trades are going to require you to have a much wider stop — in that case of **8 to 10 percent** —
and then you are not likely to get shaken out. But even a 10 percent stop can sometimes shake you
out.

**[13:20]** So that's the complexities of trading EPs. That's why EP is one of the strategies which I
use, and it's not the only strategy. **Delayed-reaction EP** is another thing which I am using
nowadays, and besides that I have better strategies now than EPs which I use. But it's one of the
strategies which can be used during the earnings season to find these explosive moves like ASPN and
TMDX, and profit from it.

---

## 5. Episodic Pivots — delayed entry

**File:** `Episodic Pivots Delayed Entry.mp4` · **Length:** 4:05
**Focus:** the **short** side

### Key points

- **No, you don't have to enter an EP on the day of the event** — especially on the short side.
- Shorting on the gap-down day is often high risk: the stock gaps down, **recovers**, rallies a
  couple of days, and *then* the real breakdown starts.
- Why the bounce happens: traders who shorted **in anticipation** of bad earnings cover into the
  gap, and day traders pile on.
- The good entry is **the next day, or after a weak 3–4 day rally**, when it starts breaking down
  again. Lower risk, tighter stop.
- Profit expectation on the short side is smaller than the long side — the long side is unlimited.
- The same delayed-reaction logic works on the long side.

### Transcript

**[00:00]** Do you need to enter an episodic pivot on the day of the entry? And the answer is **no,
not necessarily** — especially on the short side.

**[00:09]** On the short side, if you are trading an episodic pivot where a stock had very negative
news or missed earnings, then actually entering on the day of earnings itself can be a **very high
risk trade**. Because what happens is the stock might gap down, and it recovers, and it rallies for
a couple of days, and then **the real breakdown starts after some days**.

**[00:31]** So **delayed reaction to earnings**, or delayed reaction to an episodic pivot, is a very
good setup. In this kind of thing what you do is you don't short it, or you don't go long, on the
day the episodic pivot is. And especially in this video I am going to focus on the short side.

**[00:49]** And on the short side, this is a very good setup where you can find stocks which had
negative earnings or they missed earnings, and then they gapped down or they went down, and then
they bounced back for a couple of days — sometimes it is just a two- or three-day bounce — and when
they start breaking down, and if you enter on that particular day, **it gives you a lower risk
trade**.

**[01:11]** So here are a couple of examples of these kinds of trades which I am going to show you on
TC2000.

#### Example: SMTC (Semtech)

**[01:20]** So let's look at SMTC as an example of this, where there was an earnings news and after
that news the stock gapped down.

![SMTC (Semtech Corp) daily chart in TC2000 — the earnings gap-down, the intraday recovery, then the sustained breakdown](screenshots/delayed-01-smtc.jpg)

*SMTC. The gap-down day recovered; the second-day entry gave the low-risk short, and the stock then
trended down persistently.*

**[01:29]** Now if you try to short it on the gapped-down day, it recovered for the rest of the day.
But **second-day entry was very good**, because it gives you a very low-risk kind of entry. And
subsequently, if you didn't manage to do the second-day entry, subsequently the other entry — and
after that the stock has gone down 18 to 15%.

#### Example: NET (Cloudflare)

**[01:49]** Basically a couple of days ago, NET had earnings. The earnings miss was big on NET, but
in this case what happened with that miss in earnings is that this particular stock actually
**recovered**.

![NET (Cloudflare) daily chart showing the earnings miss, the recovery day, and the subsequent decline](screenshots/delayed-02-net.jpg)

*NET — the classic trap. The earnings miss is followed by a recovery day driven by short covering,
then the real move down.*

**[02:04]** And this happens because there is a tendency of **those who are short in anticipation of
negative earnings to cover their trade**, and then the rest of the day traders pile on, and the
stock rebounds.

**[02:18]** But after that, **next day, shorting it was a very low-risk kind of entry** for a possible
trade where the stock can continue to go down, because there is a catalyst for this particular
trade.

#### Example: CRDO (Credo Technology)

**[02:29]** Similarly, if you look at **CRDO** — CRDO had news which was very negative news. It gapped
down, but nothing really happened on that particular day, and then it goes **sideways**, and then it
breaks down. And from the breakdown, the stock went down **20%**.

![CRDO (Credo Technology Group Holding Ltd) daily chart — gap down on news, sideways consolidation, then the breakdown](screenshots/delayed-03-crdo.jpg)

*CRDO — a variant where instead of bouncing, the stock goes sideways after the gap, then breaks
down for a 20% move.*

#### Example: W (Wayfair)

**[02:46]** Similarly **W** is an example of this, where the stock had this big news catalyst, and
then after that it recovered for 3 to 4 days, and then on this particular day there was an
opportunity to short it.

![W (Wayfair) daily chart — the news catalyst, a 3–4 day recovery, then the short entry point](screenshots/delayed-04-w.jpg)

*Wayfair — the 3-to-4-day weak rally after the catalyst, which is where the low-risk short entry
sits.*

#### Example: EYE (National Vision Holdings)

![EYE (National Vision Holdings Inc) daily chart showing the same delayed-reaction short pattern](screenshots/delayed-05-eye.jpg)

*EYE — another instance of the same structure.*

**[03:00]** So **delayed reaction to earnings is a very good strategy**, because if you try to short
on the day of the earnings, unless you are early you might not get the best risk/reward. But after
a weak rally of 3 to 4 days — or sometimes the best entry is on the next day — is a very good entry.

**[03:20]** So this is another example of a trade like this.

**[03:22]** Now obviously, when you are trading the episodic pivot on the short side, **you are not
going to get the same kind of profit as what you get on the long side**, because on the long side
the profit potential is unlimited. On the short side you will have to be happy with smaller profit.

**[03:39]** So this delayed reaction to earnings is a very good setup. And for those of you who cannot
enter an episodic pivot on the day of the entry — or the risk might be too high because of the stops
involved — that delayed reaction to earnings, or delayed reaction to an episodic pivot, is an entry
strategy which can work very well. And **this can work even on the long side.**

---

## Consolidated method summary

Pulling the five videos together into one workflow.

### Stage 1 — Find (pre-market / post-market)

- Run a pre-market gainers scan (he uses TC2000) plus an "up 3%+ with earnings" scan.
- The universe is stocks that **reported earnings last night / this morning**.
- 95% of the work is done outside market hours. The chart pattern is the least important input.
- Ignore anything that is just "an earnings breakout" — that is not the setup.

### Stage 2 — Research the catalyst

For each candidate, in order:

1. **The Fly** — the headline, the numbers, and the after-hours reaction.
2. **Zacks** (free) — earnings-surprise table.
3. **Earnings Whisper** — EPS surprise %, EPS growth, revenue surprise %, revenue growth.
4. **MarketSmith / MarketSurge** — sales & earnings trend, profitability, **fund count**, float,
   short interest.
5. **Fidelity → Compustat Company Research** — long sales history, margins, peer-group relative
   performance.
6. **Analyst price-target raises** — count them, and size them against the current price.

The structural requirement: the stock must have been **going sideways / neglected** into the
earnings. A stock already rallying hard into the print has priced it in.

### Stage 3 — Score the explosiveness

| Want | Why |
|---|---|
| Sideways for 2–3 months prior | The move isn't priced in |
| Small float | Supply constraint |
| Short interest > 5 days | Forced covering |
| **Low** fund ownership | Funds must chase after the fact |
| Low prior volume | Nobody was watching |
| Little prior news flow | Genuine neglect |
| 3+ analyst PT raises | Institutional validation of new information |
| Guidance far above consensus | The market has to reprice |
| Market cap < $10B | Above ~$20B the stock physically can't move like this |

### Stage 4 — Enter

- **Default: delayed entry**, roughly 1 minute after the open — let the opening shakeout resolve,
  enter as it turns back up. He still usually gets filled within the first minute.
- **OPG / market-on-open** only on very high conviction, and it works best when the gap is small
  or absent. Must be placed before 9:28 and cannot be modified.
- **Check the last 2–4 earnings reactions on that specific stock** to predict whether it will
  shake out at the open.
- **Intraday lower-time-frame entries** (opening-range breakout, shakeout, exhaustion) are for day
  traders.
- **Pre-market entry on the print** works on large liquid names only, needs speed and a proper
  platform, and pre-market allows limit orders only with stops that don't behave normally.
- Expect to need an **8–10% stop**. If you keep getting shaken out, **reduce size and widen the
  stop** rather than tightening it.

### Stage 5 — Or don't enter on the day at all

- **Large caps (> ~$20B)**: skip the event day. They pull back and give a better
  **delayed-reaction** entry (his MU and GOOGL examples).
- **Short side**: entering on the gap-down day is usually the worst risk/reward, because
  anticipatory shorts cover into it. Wait for the 1–4 day bounce to fail, then short the breakdown
  (SMTC, NET, CRDO, W, EYE).
- Accept smaller profits on the short side — the long side is the one with unlimited upside.

---

*Screenshots referenced above are in `screenshots/`. Timestamps refer to the source `.mp4` files.*
