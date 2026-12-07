"""Pastimes (f332): praying, gambling and haggling as actions of their own - three things players kept typing that the interpreter could
only file under `other` (an improvisation with a roll and a mark) or turn into talk. Each is now a kind in engine/actions.py with a handler
here, a rule in data/rules/pastimes.yaml, and a deed the world notices (engine/domain_events.py Prayed, Gambled; a haggle that lands is a
Traded like any purchase).

Haggle is the one that cuts across another system: a buy with a persuasion check first. engine/checks run as `checks` on an intent turn a
social check into talk (scenes/check_actions.py run_checks); haggle rolls the check itself and then buys, so bargaining ends with a price."""
from __future__ import annotations

import re
from pathlib import Path

import yaml
from core import yamlio

from engine import regard                                   # (f480)
from engine import checks, clock, money, presence, purse
from ui import console

ROOT = Path(__file__).resolve().parent.parent
PT = yamlio.safe_load((ROOT / "data" / "rules" / "pastimes.yaml").read_text(encoding="utf-8"))


def public_wager_rules(npc):
    """(c208) A player may ask about the table before they put any coin on it."""
    rules = PT["gamble"]
    if npc.role not in rules["roles"]:
        return {}
    return {"wager": {"usual_stake": money.words(rules["default_stake"]),
                      "minimum_stake": money.words(1), "required_entry_fee": money.words(0),
                      "stake_chosen_by": "the person proposing a wager", "minutes": rules["minutes"],
                      "net_change_in_stakes": rules["payout"].copy()}}


class PastimeActions:
    haggle_factor = 1.0                 # (f332) the price a haggle won, read by the quoting (scenes/shop_actions.py quote_ware) for one purchase

    # ---------- pray

    def on_pray(self, intent, text: str) -> None:
        """A prayer or a small rite, at a temple or anywhere: the faith of the place colours it, the priest hears it, the companions see it."""
        from engine import faith
        from engine.domain_events import Prayed
        P = PT["pray"]
        at_temple = self.place.type in P["temple_types"]
        god = faith.god_of(self.world, self.player.location)
        priest = next((n for n in self.present if n.role in ("priest", "acolyte", "water_priest")), None)
        self.advance(P["minutes"])
        self.notice(Prayed(minute=self.minutes, place=self.player.location, witnesses=tuple(n.id for n in self.present),
                           npc=priest.id if priest else "", name=priest.label(self.acting) if priest else "", god=god["name"] if god else "", temple=at_temple),
                    *([priest] if priest else []))
        self.store.save_player(self.player)
        where = f"at {self.place.name}" + (", before its altar" if at_temple else "")
        tone = (f" The faith here is {god['name']}: it cares for {god['cares']}; its faithful reach for {god['imagery']}; in daily life, {god['habits']}."
                if god else " No god is named here; the prayer is the player's own.")
        self.weight_hint = "rich"
        self.narrate(f"THE PLAYER PRAYS {where}: {intent.summary or text}.{tone} Show it as it would be seen - the posture, the quiet, what the "
                     f"place does around them" + (f"; {priest.label(self.acting)} notices and lets them be" if priest else "") + ". Nobody answers from on high; "
                     "nothing is gained but the moment.", text)

    # ---------- gamble
    def wager_opponent(self, goal):
        return next((n for n in presence.people_at_station(self, goal.actor)
                     if n.id == goal.target and n.role in PT["gamble"]["roles"]), None)

    def wager_terms(self, goal):
        """Bind an exact offer to this character, a present eligible opponent and the native game."""
        player = self.player_of(goal.actor)
        game = PT["gamble"]
        who = self.wager_opponent(goal)
        if who is None or goal.actor != self.acting or not 0 < goal.stake <= int(player.character.coins * game["max_share"]):
            return None
        return dict(actor=goal.actor, target=who.id, name=who.label(goal.actor), place=player.location, spot=player.spot,
                    stake=goal.stake, minutes=game["minutes"], odds=self.wager_odds(player.character),
                    payouts={degree: round(goal.stake * factor) for degree, factor in game["payout"].items()})

    @staticmethod
    def wager_odds(character):
        game = PT["gamble"]
        odds = game["odds"] + (character.attributes.wisdom - checks.RULES["attribute_center"]) * game["insight_weight"]
        return max(checks.RULES["min"], min(checks.RULES["max"], odds))

    def on_gamble(self, intent, text: str) -> None:
        """Dice or cards with whoever will play: a stake, a roll with the house's edge and a little wit, coin won or lost, and a word that goes round."""
        G = PT["gamble"]
        if self.store.contract_pilot:
            # (c208) A legacy repair cannot spend a stake in an enrolled campaign.
            self.refuse("That choice is no longer available.")
            return
        c = self.player_of(self.acting).character
        who = next((n for n in self.present if n.id == intent.target), None) or next((n for n in self.present if n.role in G["roles"]), None)
        if who is None:
            self.refuse("Nobody here will play.")
            return
        stake = self.coin_amount(intent.item or "") or self.coin_amount(text) or G["default_stake"]
        stake = min(stake, int(c.coins * G["max_share"]))
        if stake <= 0:
            self.refuse(f"You have nothing to stake. Purse: {money.fmt(c.coins)}")
            return
        self.settle_wager(self.acting, who, stake, intent.summary or text, text)

    def settle_wager(self, actor_id, who, stake, description, text, *, contract=False):
        """Settle the native throw using the opponent and stake the caller has bound."""
        from engine.domain_events import Gambled
        G = PT["gamble"]
        c = self.player_of(actor_id).character
        before = c.coins
        start = self.minutes
        odds = self.wager_odds(c)
        degree, rolled = checks.roll(odds, self.rng, c=c)
        console.debug(f"gamble: {odds:.0f}% - rolled {rolled}: {degree}; stake {stake}")
        won = round(stake * G["payout"][degree])
        won = max(won, -c.coins)                                         # (f805) the clamp first, so the words, the deed and the line agree
        if won:                                                          # (f805) one purse: the play's passage names no amount
            name = who.label(actor_id)
            purse.move(c, won, "wager", **({"by": who.id} if won > 0 else {"to": who.id}),
                       say=(f"The player has won {money.words(won)} at a game with {name}" if won > 0 else
                            f"The player has lost {money.words(-won)} at a game with {name}") + "; it is settled.")
        self.advance(G["minutes"])
        event = Gambled(minute=self.minutes, place=self.player_of(actor_id).location, by=actor_id, witnesses=(who.id,),
                        npc=who.id, name=who.label(actor_id), amount=stake, won=won)
        self.notice(event, who)
        self.store.save_player(self.player_of(actor_id))
        line = (f"Won {money.fmt(won)}" if won > 0 else f"Lost {money.fmt(-won)}" if won < 0 else "Broke even") + f" at {money.fmt(stake)} a throw. Purse: {money.fmt(c.coins)}"
        console.ledger(line)
        if contract:
            return dict(branch=degree, actor=event.by, target=event.npc, stake=event.amount, change=c.coins - before,
                        payout=event.won, minutes=self.minutes - start, page=line)
        outcome = ("WINS, and well" if degree == "strong success" else "WINS" if won > 0 else "LOSES the stake" if won < 0 else "comes out even")
        self.narrate(f"THE GAME HAS DECIDED: the player gambles with {who.label(actor_id)} ({description}) and {outcome}. "
                     "Show the play as it would be seen - hands, dice or cards, the faces round the table - and the coin changing hands. "
                     "Nothing else is won or lost.", text)

    # ---------- haggle

    def only_asks(self, text: str) -> bool:
        """(f660) A line that asks about a deal and says nothing of making it: a question, with no word of buying (the buy kind's own,
        "I'll take it", "I'll have")."""
        from engine import actions
        low = " ".join((text or "").lower().split())
        buy = actions.BY_KIND["buy"].verbs + actions.BY_KIND["buy"].words + ("i'll take", "i will take", "take it", "i'll have", "deal")
        asks = "?" in low or bool(re.match(r"(what|how|do|does|have|is|are|can|could|would|will)\b", low))
        return asks and not any(re.search(rf"\b{re.escape(w)}\b", low) for w in buy if w not in ("sleep", "rest"))

    def on_haggle(self, intent, text: str) -> None:
        """Bargaining before a purchase: a persuasion check against the seller; a landing one buys at the price it won, a failing one buys nothing
        and the seller thinks a little less of the stranger."""
        H = PT["haggle"]
        sellers = [n for n in self.present if self.wares_of(n) or self.world.roles[n.role].stock]
        chosen = self.seller_of(self.acting, intent.ware, intent.target, intent.item, text, self.target_hint(intent))   # (f845) the purchase's
        if self.only_asks(text):                         # (f660) asking what is sold, or what it costs, buys nothing: it is a word with them
            from scenes import markup                    # (f824) what was said, decided once
            to = chosen.npc or next((n for n in sellers if n.id == intent.target), sellers[0] if sellers else None)
            if to is None:
                self.refuse("No one here is selling anything.")
                return
            self.on_talk(intent.model_copy(update={"kind": "talk", "target": to.id, "speech": markup.spoken(intent, text)}), text)
            return
        if chosen.npc is None:                           # (f845) no one here sells it: refused before any roll, at no cost
            self.refuse(chosen.why)
            return
        seller = chosen.npc
        if seller.tier == "background":
            from npc.life import promote
            promote(seller, self.store, self.world, self.catalog)
        degree = self.resolve("persuasion", seller, talking=False, text=text)
        self.last_social = ("persuasion", degree, seller.id)
        factor = H["discount"].get(degree)
        if factor is None:
            regard.step(seller, self.acting, H["annoyed_trust"], cause="annoyed", minute=self.minutes)   # (f480)
            self.advance(clock.TALK_MINUTES)
            self.narrate(f"THE GAME HAS DECIDED: the player tries to beat {seller.label(self.acting)} down on a price ({intent.summary or text}) and gets nowhere: "
                         "the price stands and the seller is a little cooler for being asked. Show the exchange; nothing is bought.", text)
            return
        self.haggle_factor = factor
        try:
            console.note(f"{seller.label(self.acting)} comes down {round((1 - factor) * 100)}%.")
            intent.target = seller.id
            self.on_buy(intent, text)
        finally:
            self.haggle_factor = 1.0
