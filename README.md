# BigWigs for WoW 7.3.5 (Legion) — v98.1+legion1

A fork of [BigWigs](https://github.com/BigWigsMods) **v98.1**, the last release that
targets the 3.3.5-era/`70300` API surface, kept alive for Legion-expansion private
servers running the real **7.3.5 client**. It is v98.1 plus a small set of reviewed
fixes; it is not a rebuild, and it is not affiliated with the BigWigs team.

Upstream BigWigs moved on to retail. Their maintained
[`BigWigsMods/BigWigs_Legion`](https://github.com/BigWigsMods/BigWigs_Legion) is the
*Legion content pack for modern BigWigs* — great on retail, but it loads under the
modern core API (`IsEngaged`, `GetPlayerAura`, `SAY_COUNTDOWN`, `UnitDebuff` extra
args) and **will not load on a 7.3.5 client**. This repo is the other direction: the
7.3.5 core, kept running, with their Legion fixes backported where the old API can
actually take them.

## Install

Unzip into `Interface/AddOns/`. The archive has the addon folders at its root, so you
end up with `Interface/AddOns/BigWigs`, `Interface/AddOns/BigWigs_Core`, and so on.
**All of them are required** — the packs depend on `BigWigs`, `BigWigs_Core` and
`BigWigs_Options`:

```
BigWigs  BigWigs_Core  BigWigs_Options  BigWigs_Plugins
BigWigs_Nighthold  BigWigs_TombOfSargeras  BigWigs_TrialOfValor
BigWigs_Nightmare  BigWigs_Antorus  BigWigs_BrokenIsles  BigWigs_ArgusInvasionPoints
```

Remove any older `BigWigs*` folders first (a leftover v96 `BigWigs` core next to these
breaks the load order). Nothing here replaces `BigWigs_Classic`, `BigWigs_WarcraftI`,
… — if you have those from another build they still work.

`/bwv` prints the build: `BigWigs 99 (legion98.1)`.

## What changed vs stock v98.1

`git diff upstream-v98.1 HEAD` is the complete diff; each change is its own commit.

| Change | Why |
|---|---|
| **Raid Bosses options tab fixed** (`BigWigs_Options/Options.lua`) | On a 7.3.00 client `C_ChatInfo` is nil, and the header that seeds the tree was decided by a chain of nil checks; on a v98.1-only addon set the tab rendered **empty** (headers on the left, no zones/encounters). The tab is now pinned to the Legion-era headers (`BigWigs_Legion` + the seven Legion packs) instead of guessing. Reported for v98.1 by Aeldrum, fixed upstream in v99. |
| **Alert backports** (Kingaroth, TheSoultakers, Odyn, Messages) | Upstream `c1e3372` "Fix various option flags": those modules raised `Say`/`Flash` for spell ids whose option row never declared the flag, and v98.1 gates every alert through `checkFlag()` — so the alerts were **silently dead**: Echo of Fury, Wretched Smoke, Odyn's Flash call-outs. Plus upstream v99's `817f9c0`, which makes a font change apply without `/reload`. |
| **Version wire** (`Loader.lua`: `BIGWIGS_VERSION = 99`, `myGitHash = "legion98.1"`) | Lets people running stock BigWigs in your group see the out-of-date message. See below. |
| **No Battle for Azeroth packs** | `BigWigs_Uldir` was dropped from the import: it is 8.0 content that cannot fire on a 7.3.5 client. |
| **Victory sound** (`BigWigs/Sounds/VictoryClassic.ogg`) | Local re-encode of the long-used victory jingle (this client's build has used it since v96). Media only — delete the file and `/reload` to get upstream's back. |

### Deliberately *not* backported

Audited all 123 upstream `BigWigs_Legion` commits. The rest don't apply, and forcing
them would break the addon rather than fix it:

* **API-incompatible on 7.3.5** — `UnitCastingInfo`/`UnitChannelInfo` arg-order changes
  (8.0+), `boss:IsEngaged()` (replaces the old `self.state.ACTIVE`), `GetPlayerAura`
  (now returns two auras), `SAY_COUNTDOWN` (not in v98.1's `coreToggles`),
  `UnitDebuff`'s extra spell-id args (v98.1's wrapper is two-arg, so they are silently
  ignored), `GetUnitAttribute("unitClass")`.
* **Not needed in v98.1** — the Cenarius / Nazak-Anjul crash fixes for delayed
  `RegisterUnitEvent` after a pull ends: v98.1's `unitEventMap` auto-creates its
  sub-tables (`metaMap` `__index`), so the failing path doesn't exist.
* **Cosmetic** — icon swaps, label re-flows, TOC/interface bumps, locale refreshes.

## Out-of-date alerts (why raidmates get nagged)

BigWigs broadcasts a plain **integer** version on `raid`/`party`/`raid_warning`
(`Q^98^…` from stock, `V^99^legion98.1` from this fork) and `Loader.printOutOfDate()`
compares it. Upstream v98 **and** v98.1 both broadcast `98` — the point release exists
only in the TOC label — so the fork had to move to `99`. Effects:

* users on stock v98/v98.1 get the usual chat line pointing them at an updater
  (*which on a private client installs a build that cannot load — read the message*);
* users still on v96 get the loud tier: red `RaidWarning` line plus a popup saying
  their addon is 3 releases behind.

Caveat: upstream's thresholds are group-wide and require **more than one** person to be
ahead (`warnedOutOfDate > 1`), so a single person on this fork nags nobody. If you want
one fork user to be enough, that's a one-line change in each of the three
`printOutOfDate` branches.

## Tools

```sh
python3 tools/optaudit.py        # audit: Say/Flash/Proximity calls whose spell id
                                 # has no matching flag row in GetOptions()
./tools/make-zip.sh              # build the release archive from this checkout
```

`optaudit.py` is how the dead-alert bugs above were found; it reports 0 findings on this
tree. Run it from the repo root.

## License / attribution

BigWigs is © BigWigsMods. Its TOC states:

> `## X-License: All Rights Reserved: You are free to fork and modify on GitHub, please ask us about anything else.`

so this repo is a GitHub fork as permitted by that line, with upstream's TOC license and
website lines intact and no claim of ownership. Upstream is not responsible for this
build, and their release channels (CurseForge / Twitch / wowinterface) serve builds for
retail-era clients, **not** this one — do not use an addon updater on a 7.3.5 client.
If you want to change anything beyond forking here, ask the BigWigs team first, as their
license line asks.
