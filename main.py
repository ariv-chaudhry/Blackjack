import random
import os
import time

# ─── ANSI Colors ────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
CYAN   = "\033[96m"
WHITE  = "\033[97m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

# ─── Card suits & ranks ─────────────────────────────────────
SUITS  = {"♠": "black", "♥": "red", "♦": "red", "♣": "black"}
RANKS  = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
VALUES = {"A": 11, "2": 2, "3": 3, "4": 4, "5": 5,
          "6": 6,  "7": 7, "8": 8, "9": 9, "10": 10,
          "J": 10, "Q": 10, "K": 10}

# ─── Number of decks ────────────────────────────────────────
NUM_DECKS = 6


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def color_suit(suit):
    if SUITS[suit] == "red":
        return f"{RED}{suit}{RESET}"
    return f"{WHITE}{suit}{RESET}"


def card_str(card, hidden=False):
    """Return a single-line card representation."""
    if hidden:
        return f"{BLUE}[??]{RESET}"
    rank, suit = card
    suit_colored = color_suit(suit)
    return f"{BOLD}[{rank}{suit_colored}]{RESET}"


def draw_hand(hand, label, hide_second=False):
    """Print a labeled hand of cards."""
    cards = ""
    for i, card in enumerate(hand):
        if hide_second and i == 1:
            cards += f"{BLUE}[??]{RESET} "
        else:
            rank, suit = card
            suit_colored = color_suit(suit)
            cards += f"{BOLD}[{rank}{suit_colored}]{RESET} "
    score = hand_value(hand)
    if hide_second:
        print(f"  {CYAN}{label}{RESET}: {cards.strip()}   {DIM}(score hidden){RESET}")
    else:
        bj = f"  {YELLOW}★ BLACKJACK! ★{RESET}" if score == 21 and len(hand) == 2 else ""
        bust = f"  {RED}BUST!{RESET}" if score > 21 else ""
        print(f"  {CYAN}{label}{RESET}: {cards.strip()}   {BOLD}= {score}{RESET}{bj}{bust}")


def build_shoe(num_decks=NUM_DECKS):
    deck = [(rank, suit) for suit in SUITS for rank in RANKS] * num_decks
    random.shuffle(deck)
    return deck


def hand_value(hand):
    value = sum(VALUES[rank] for rank, _ in hand)
    aces  = sum(1 for rank, _ in hand if rank == "A")
    while value > 21 and aces:
        value -= 10
        aces -= 1
    return value


def is_blackjack(hand):
    return len(hand) == 2 and hand_value(hand) == 21


def is_bust(hand):
    return hand_value(hand) > 21


def is_pair(hand):
    return len(hand) == 2 and hand[0][0] == hand[1][0]


def can_double(hand, chips, bet):
    return len(hand) == 2 and chips >= bet


def can_split(hand, chips, bet):
    return is_pair(hand) and chips >= bet


def deal_card(shoe):
    if len(shoe) < 15:
        print(f"\n{YELLOW}  ♻  Reshuffling shoe...{RESET}")
        time.sleep(1)
        shoe[:] = build_shoe()
    return shoe.pop()


# ─── Dealer AI ──────────────────────────────────────────────
def dealer_play(dealer_hand, shoe):
    """Dealer hits on soft 16 and below, stands on soft 17+."""
    while hand_value(dealer_hand) < 17:
        dealer_hand.append(deal_card(shoe))
    return dealer_hand


# ─── Outcome evaluation ─────────────────────────────────────
def evaluate(player_hand, dealer_hand, bet, is_blackjack_player=False):
    pv = hand_value(player_hand)
    dv = hand_value(dealer_hand)
    dbj = is_blackjack(dealer_hand)

    if is_bust(player_hand):
        return -bet, f"{RED}Bust — you lose ${bet}.{RESET}"

    if is_blackjack_player and not dbj:
        winnings = int(bet * 1.5)
        return winnings, f"{YELLOW}★ Blackjack! You win ${winnings}! ★{RESET}"

    if dbj and not is_blackjack_player:
        return -bet, f"{RED}Dealer Blackjack — you lose ${bet}.{RESET}"

    if dbj and is_blackjack_player:
        return 0, f"{YELLOW}Both Blackjack — Push! Bet returned.{RESET}"

    if is_bust(dealer_hand):
        return bet, f"{GREEN}Dealer busts! You win ${bet}!{RESET}"

    if pv > dv:
        return bet, f"{GREEN}You win ${bet}!{RESET}"
    elif pv < dv:
        return -bet, f"{RED}Dealer wins — you lose ${bet}.{RESET}"
    else:
        return 0, f"{YELLOW}Push — tie! Bet returned.{RESET}"


# ─── Insurance ──────────────────────────────────────────────
def offer_insurance(player_chips, bet):
    """Returns insurance bet amount (0 if declined)."""
    max_ins = bet // 2
    if max_ins == 0:
        return 0
    print(f"\n  {YELLOW}Dealer shows an Ace. Insurance? (max ${max_ins}){RESET}")
    print(f"  {DIM}(Insurance pays 2:1 if dealer has Blackjack){RESET}")
    choice = input(f"  {BOLD}Take insurance? [y/n]: {RESET}").strip().lower()
    if choice == "y":
        while True:
            try:
                amount = int(input(f"  Insurance bet (1–{max_ins}): $"))
                if 1 <= amount <= max_ins and amount <= player_chips:
                    return amount
                print(f"  {RED}Invalid amount.{RESET}")
            except ValueError:
                print(f"  {RED}Please enter a number.{RESET}")
    return 0


# ─── Player turn ────────────────────────────────────────────
def player_turn(hands_info, shoe, dealer_hand, chips):
    """
    hands_info: list of dicts {hand, bet, doubled, surrendered}
    Returns updated list.
    """
    completed = []

    for idx, info in enumerate(hands_info):
        hand = info["hand"]
        bet  = info["bet"]
        label = f"Your Hand" if len(hands_info) == 1 else f"Hand {idx + 1}"

        print(f"\n  {BOLD}─── {label} (Bet: ${bet}) ───{RESET}")

        while True:
            draw_hand(dealer_hand, "Dealer", hide_second=True)
            draw_hand(hand, label)
            print(f"  {DIM}Chips: ${chips}{RESET}\n")

            if is_bust(hand) or hand_value(hand) == 21:
                break

            # Build options
            options = {"h": "Hit", "s": "Stand"}
            if can_double(hand, chips, bet):
                options["d"] = "Double Down"
            if can_split(hand, chips, bet) and len(hands_info) < 4:
                options["p"] = "Split"
            if len(hand) == 2:
                options["r"] = "Surrender"

            opts_str = "  ".join(
                f"{BOLD}[{k.upper()}]{RESET} {v}" for k, v in options.items()
            )
            print(f"  {opts_str}")
            choice = input(f"  {BOLD}Action: {RESET}").strip().lower()

            if choice == "h" and "h" in options:
                hand.append(deal_card(shoe))

            elif choice == "s" and "s" in options:
                break

            elif choice == "d" and "d" in options:
                chips -= bet
                bet   *= 2
                info["bet"] = bet
                info["doubled"] = True
                hand.append(deal_card(shoe))
                draw_hand(hand, label)
                print(f"  {CYAN}Doubled down! Bet is now ${bet}.{RESET}")
                break

            elif choice == "p" and "p" in options:
                # Split the pair
                split_card = hand.pop()
                hand.append(deal_card(shoe))
                new_hand = [split_card, deal_card(shoe)]
                chips -= bet  # Extra bet for new hand
                new_info = {"hand": new_hand, "bet": bet, "doubled": False, "surrendered": False}
                hands_info.insert(idx + 1, new_info)
                print(f"  {CYAN}Split! Playing two hands.{RESET}\n")
                # Continue playing current (modified) hand
                continue

            elif choice == "r" and "r" in options:
                info["surrendered"] = True
                print(f"  {YELLOW}Surrendered. Half bet returned (${bet // 2}).{RESET}")
                chips += bet // 2
                break

            else:
                print(f"  {RED}Invalid choice.{RESET}")
                continue

        info["hand"] = hand
        info["bet"]  = bet
        completed.append(info)

    return completed, chips


# ─── Display table ──────────────────────────────────────────
def display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=True):
    clear()
    print(f"\n{BOLD}{CYAN}{'═'*56}{RESET}")
    print(f"{BOLD}{CYAN}  ♠  B L A C K J A C K  ♣           Round {round_num}{RESET}")
    print(f"{BOLD}{CYAN}{'═'*56}{RESET}")
    print(f"  {YELLOW}Chips: ${chips}{RESET}\n")
    draw_hand(dealer_hand, "Dealer", hide_second=hide_dealer)
    print()
    for i, info in enumerate(hands_info):
        lbl = "Your Hand" if len(hands_info) == 1 else f"Hand {i+1}"
        draw_hand(info["hand"], lbl)
    print(f"\n{DIM}{'─'*56}{RESET}")


# ─── Betting prompt ─────────────────────────────────────────
def get_bet(chips):
    while True:
        try:
            print(f"\n  {DIM}Quick bets: [1] $10  [2] $25  [3] $50  [4] $100  [5] $250{RESET}")
            raw = input(f"  {BOLD}Your bet: ${RESET}").strip()
            quick = {"1": 10, "2": 25, "3": 50, "4": 100, "5": 250}
            bet = quick.get(raw, None) or int(raw)
            if 1 <= bet <= chips:
                return bet
            print(f"  {RED}Bet must be between $1 and ${chips}.{RESET}")
        except ValueError:
            print(f"  {RED}Please enter a valid number.{RESET}")


# ─── Statistics tracker ─────────────────────────────────────
class Stats:
    def __init__(self):
        self.wins = self.losses = self.pushes = self.blackjacks = self.busts = 0
        self.biggest_win = self.biggest_loss = 0

    def record(self, net, label):
        if net > 0:
            self.wins += 1
            self.biggest_win = max(self.biggest_win, net)
        elif net < 0:
            self.losses += 1
            self.biggest_loss = min(self.biggest_loss, net)
        else:
            self.pushes += 1

    def show(self, chips, starting_chips):
        net = chips - starting_chips
        net_str = f"{GREEN}+${net}{RESET}" if net >= 0 else f"{RED}-${abs(net)}{RESET}"
        print(f"\n{BOLD}{CYAN}  ── SESSION STATS ──{RESET}")
        print(f"  Wins:       {GREEN}{self.wins}{RESET}")
        print(f"  Losses:     {RED}{self.losses}{RESET}")
        print(f"  Pushes:     {YELLOW}{self.pushes}{RESET}")
        print(f"  Blackjacks: {YELLOW}{self.blackjacks}{RESET}")
        print(f"  Net:        {net_str}")
        print(f"  Biggest Win:  {GREEN}${self.biggest_win}{RESET}")
        print(f"  Biggest Loss: {RED}${abs(self.biggest_loss)}{RESET}\n")


# ─── Main game ──────────────────────────────────────────────
def main():
    clear()
    print(f"""
{BOLD}{CYAN}
  ╔══════════════════════════════════════════╗
  ║          ♠  BLACKJACK  ♣                ║
  ║      Welcome to the Casino Floor        ║
  ╚══════════════════════════════════════════╝
{RESET}
  {DIM}• {NUM_DECKS}-deck shoe  • Dealer stands on soft 17
  • Blackjack pays 3:2  • Insurance available
  • Double down, split pairs, and surrender allowed{RESET}
""")

    while True:
        try:
            starting_chips = int(input(f"  {BOLD}Buy-in chips: ${RESET}").strip())
            if starting_chips >= 10:
                break
            print(f"  {RED}Minimum buy-in is $10.{RESET}")
        except ValueError:
            print(f"  {RED}Please enter a number.{RESET}")

    chips = starting_chips
    shoe  = build_shoe()
    stats = Stats()
    round_num = 0

    while chips > 0:
        round_num += 1
        clear()
        print(f"\n{BOLD}{CYAN}  Round {round_num}   Chips: ${chips}{RESET}\n")

        # ── Bet ───────────────────────────────────────────────
        bet = get_bet(chips)
        chips -= bet

        # ── Deal ─────────────────────────────────────────────
        player_hand = [deal_card(shoe), deal_card(shoe)]
        dealer_hand = [deal_card(shoe), deal_card(shoe)]
        hands_info  = [{"hand": player_hand, "bet": bet, "doubled": False, "surrendered": False}]

        display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=True)

        # ── Insurance ─────────────────────────────────────────
        insurance_bet = 0
        if dealer_hand[0][0] == "A":
            insurance_bet = offer_insurance(chips, bet)
            if insurance_bet:
                chips -= insurance_bet

        # ── Check immediate dealer BJ ─────────────────────────
        dealer_bj = is_blackjack(dealer_hand)
        if insurance_bet and dealer_bj:
            ins_win = insurance_bet * 2
            chips += insurance_bet + ins_win
            print(f"\n  {GREEN}Insurance pays! +${ins_win}{RESET}")
        elif insurance_bet and not dealer_bj:
            print(f"\n  {RED}No dealer Blackjack. Insurance lost.{RESET}")

        # ── Player Blackjack check ────────────────────────────
        player_bj = is_blackjack(player_hand)
        if player_bj and dealer_bj:
            display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=False)
            net, msg = 0, f"{YELLOW}Both Blackjack — Push!{RESET}"
            chips += bet
            stats.pushes += 1
        elif player_bj:
            display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=False)
            winnings = int(bet * 1.5)
            net = winnings
            chips += bet + winnings
            msg = f"{YELLOW}★ Blackjack! You win ${winnings}! ★{RESET}"
            stats.wins += 1
            stats.blackjacks += 1
            stats.biggest_win = max(stats.biggest_win, net)
            print(f"\n  {msg}")
            input(f"\n  {DIM}Press Enter to continue...{RESET}")
            continue
        elif dealer_bj:
            display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=False)
            net = -bet
            msg = f"{RED}Dealer Blackjack — you lose ${bet}.{RESET}"
            stats.losses += 1
            stats.biggest_loss = min(stats.biggest_loss, net)
            print(f"\n  {msg}")
            input(f"\n  {DIM}Press Enter to continue...{RESET}")
            continue
        else:
            # ── Player turn ────────────────────────────────────
            hands_info, chips = player_turn(hands_info, shoe, dealer_hand, chips)

            # ── Dealer turn (only if at least one non-bust, non-surrender hand) ──
            all_bust = all(
                is_bust(i["hand"]) or i["surrendered"] for i in hands_info
            )
            if not all_bust:
                dealer_play(dealer_hand, shoe)

            # ── Evaluate each hand ─────────────────────────────
            display_table(dealer_hand, hands_info, chips, round_num, hide_dealer=False)
            print()

            for i, info in enumerate(hands_info):
                lbl = "" if len(hands_info) == 1 else f"Hand {i+1}: "
                if info["surrendered"]:
                    print(f"  {lbl}{YELLOW}Surrendered.{RESET}")
                    continue
                net, msg = evaluate(info["hand"], dealer_hand, info["bet"])
                chips += info["bet"] + net  # return bet + winnings
                stats.record(net, msg)
                print(f"  {lbl}{msg}")

        input(f"\n  {DIM}Press Enter to continue...{RESET}")

        # ── Out of chips? ─────────────────────────────────────
        if chips == 0:
            clear()
            print(f"\n  {RED}{BOLD}You're out of chips! Game over.{RESET}\n")
            stats.show(chips, starting_chips)
            again = input(f"  Play again with new buy-in? [y/n]: ").strip().lower()
            if again == "y":
                main()
            return

    # ── End of session ────────────────────────────────────────
    clear()
    print(f"\n  {BOLD}{CYAN}Thanks for playing!{RESET}\n")
    stats.show(chips, starting_chips)
    again = input(f"  Play again? [y/n]: ").strip().lower()
    if again == "y":
        main()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n  {DIM}Thanks for playing. Goodbye!{RESET}\n")