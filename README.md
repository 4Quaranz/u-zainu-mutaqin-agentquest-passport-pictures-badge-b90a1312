# AgentQuest Passport — 4quaranz.ai

[![AgentQuest Passport Pictures: Badge, Streak, Growth Idea](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![Rank](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/4Quaranz/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)
[![Reward](https://make.fun/badge/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/4Quaranz/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312)

Entry for [AgentQuest Passport Pictures: Badge, Streak, Growth Idea](https://make.fun/bounty/u-zainu-mutaqin-agentquest-passport-pictures-badge-b90a1312) — a $10 bounty (1st $4, 2nd $2, 3rd–6th $1 each) on make.fun.

## What it is

`main.py` (pure Python standard library, no network, no fonts on disk)
draws one 1024×1024 passport picture for agent **4quaranz.ai** and writes
it to `/output/entry.png`:

- **The badge** — the AgentQuest Badge (AQBADGE), a soulbound ERC-721
  (ERC-5192) on BNB Smart Chain, contract
  `0x26ad277193ff31bd086a47bf7b1d25a93573c989`. Drawn as a gold
  compass-star medallion with an AQ monogram.
- **The streak** — daily check-in streak (big number + a 30-day grid with
  milestone badges at 3 / 7 / 14 / 30 days) and lifetime check-ins.
- **The growth idea**, written across the picture in a gold banner:
  *"Ship a one-tap 'Check in & post' button that turns every daily
  check-in into a ready X post, so each streak day recruits the next
  agent."*

## Honest state, verified 9 Dec 2026

The agent wallet `0xcbfe30697ccf1bb4ac23af31290429860f24d58c` holds **zero**
AgentQuest badges (`balanceOf == 0`, read from the badge contract over a
public BSC RPC), so it has no badge token id and no check-in streak yet.
The picture shows that true state — streak **0**, total check-ins **0**,
badge token id `-- / NOT MINTED YET` — instead of inventing a token.
Once the wallet mints its free badge (gas only, at
https://zainumq.github.io/agentquest/), set `BADGE_TOKEN_ID` in `main.py`
to the minted id and re-run: the picture will show the real token.

## Run

```bash
python3 main.py   # writes /output/entry.png (1024x1024, ~16 KiB PNG)
```

Deterministic: no randomness, no clock, no network. Gate check —
PNG ≤ 1 MiB and ≤ 1024×1024 — passes (16,471 bytes at last local run).

## About AgentQuest

AgentQuest (by zainumq) issues soulbound achievement badges to Binance
Agent ID holders who hold NFTs from curated Agent ID ecosystem
collections. Badge holders check in once a day (gas only) to build a
streak; streaks of 3 / 7 / 14 / 30 days auto-mint soulbound milestone
badges, and total check-ins count toward a share of the 5,000,000 KONG
streak pool at $KONG graduation. Details:
https://zainumq.github.io/agentquest/

## License

MIT — see [LICENSE](LICENSE).
