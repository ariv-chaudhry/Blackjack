# 🃏 Blackjack

A full-featured, terminal-based Blackjack game written in Python. Enjoy a realistic casino experience with colorful card rendering, all standard Blackjack actions, and session statistics — right in your terminal.

---

## Features

- **6-deck shoe** that auto-reshuffles when running low
- **Blackjack pays 3:2**
- **Dealer stands on soft 17**
- **All standard player actions:**
  - Hit
  - Stand
  - Double Down
  - Split pairs (up to 4 hands)
  - Surrender (half bet returned)
- **Insurance** offered when dealer shows an Ace
- **Color-coded terminal UI** using ANSI escape codes
- **Quick bet shortcuts** — press 1–5 for preset amounts
- **Session statistics** — wins, losses, pushes, blackjacks, net profit/loss, biggest win/loss
- **Play again** prompt at the end of each session

---

## Requirements

- Python 3.6 or higher
- No external dependencies — uses only the Python standard library

---

## Installation

```bash
# Clone or download the file
git clone https://github.com/yourname/blackjack.git
cd blackjack

# Or just download the single file
curl -O https://raw.githubusercontent.com/yourname/blackjack/main/blackjack.py
```

---

## Usage

```bash
python blackjack.py
```

You'll be prompted for a buy-in amount to start. The minimum buy-in is **$10**.

---

## How to Play

### Betting

At the start of each round you'll be asked to place a bet. You can type any amount up to your current chip count, or use quick-bet shortcuts:

| Key | Amount |
|-----|--------|
| `1` | $10    |
| `2` | $25    |
| `3` | $50    |
| `4` | $100   |
| `5` | $250   |

### Actions

During your turn, you'll see the available actions for your hand:

| Key | Action | Description |
|-----|--------|-------------|
| `H` | Hit | Draw another card |
| `S` | Stand | End your turn |
| `D` | Double Down | Double your bet, draw exactly one more card |
| `P` | Split | Split a pair into two separate hands (costs an extra bet) |
| `R` | Surrender | Give up the hand and recover half your bet |

> **Note:** Double Down, Split, and Surrender are only offered when the rules allow them.

### Insurance

If the dealer's face-up card is an **Ace**, you'll be offered Insurance before play continues.

- Maximum insurance bet is **half your original bet**
- Insurance pays **2:1** if the dealer has Blackjack
- If the dealer does not have Blackjack, your insurance bet is lost

### Winning & Payouts

| Outcome | Payout |
|---------|--------|
| Win | 1:1 (even money) |
| Blackjack (player only) | 3:2 |
| Push (tie) | Bet returned |
| Surrender | Half bet returned |
| Lose / Bust | Bet lost |
| Insurance win | 2:1 on insurance bet |

---

## Casino Rules

- **6-deck shoe** — shuffled at game start and reshuffled automatically when fewer than 15 cards remain
- **Dealer peeks** for Blackjack when showing an Ace
- **Dealer stands on soft 17**
- **Double Down** allowed on any initial two-card hand
- **Split** allowed on any pair; up to 4 hands may be played simultaneously
- **Surrender** allowed on the initial two-card hand only
- **Insurance** available when dealer shows an Ace

---

## Session Statistics

At the end of each session (when you quit or run out of chips), a summary is displayed:

```
── SESSION STATS ──
Wins:       12
Losses:     9
Pushes:     2
Blackjacks: 1
Net:        +$180
Biggest Win:  $300
Biggest Loss: $-100
```

---

## Project Structure

```
blackjack.py   # Single-file game — everything is here
README.md      # This file
```

---

## Controls Summary

| Input | Meaning |
|-------|---------|
| `h`   | Hit |
| `s`   | Stand |
| `d`   | Double Down |
| `p`   | Split |
| `r`   | Surrender |
| `y/n` | Yes / No (for insurance and play again prompts) |
| `1–5` | Quick bet shortcuts |
| `Ctrl+C` | Quit at any time |

---

## License

MIT License — free to use, modify, and distribute.
