"""Mounts: buying one at a city stable, and choosing which one to ride."""

from engine import inventory, money, mounts
from scenes import trade_narration
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written


class MountActions:

    def stable_stock(self, location: str = "") -> list[tuple[dict, int]]:
        """(mount, price) for every mount the stable here has (or at `location`, f845), or [] outside a city."""
        town = mounts.stable_town(self.world, location or self.player.location)
        if not town:
            return []
        return [(m, self.price_of(m["price"])) for m in mounts.stock(self.world, self.store.meta.seed, town)]      # (f418) as everything else

    def show_stable(self) -> None:
        offers = self.stable_stock()
        if not offers:
            return
        c = self.player.character
        console.note("The stable here:")
        for m, price in offers:
            owned = any(x["id"] == m["id"] for x in self.player.mounts)
            need = f", needs level {m['min_level']}" if m["min_level"] > 1 else ""
            console.note(f"  {m['name']} - {money.fmt(price)} (journeys {round(m['speed'] * 100)}% shorter, "
                         f"{round(m['stamina'] * 100)}% less wearying{need})" + (" - you own one" if owned else ""))
        console.note("Say 'buy the courser' (or whichever you want). Your purse: " + money.fmt(c.coins))

    def show_mounts(self) -> None:
        """#mount: the mounts you own and the one you ride; and the stable if you are in a city."""
        if not self.player.mounts:
            console.note("You own no mount.")
        else:
            for m in self.player.mounts:
                on = " (riding)" if m["id"] == self.player.mount else ""
                console.note(f"  {m['name']}{on}: journeys {round(m['speed'] * 100)}% shorter, {round(m['stamina'] * 100)}% less wearying")
            if not self.player.mount:
                console.note("You are going on foot.")
            console.note("Say #mount followed by a name to ride it, or #mount none to go on foot.")
        self.show_stable()

    def mount_command(self, arg: str) -> None:
        arg = arg.strip().lower()
        if not arg:
            self.show_mounts()
            return
        if arg in ("none", "walk", "foot", "off", "dismount"):
            mounts.ride(self.player, "")
            self.store.save_player(self.player)
            console.action_result("You go on foot.")
            return
        pick = mounts.find(self.player.mounts, arg)
        if not pick:
            console.action_result("You don't own a mount like that." if self.player.mounts else "You own no mount.")
            return
        mounts.ride(self.player, pick["id"])
        self.store.save_player(self.player)
        console.action_result(f"You will ride {pick['name']}.")

    MOUNTS_AWAY = "Mounts are sold at the stables of the great cities."

    def mount_asked(self, actor_id: str, ware: str, item: str, text: str):
        """(f845) A mount these words buy, read as mount_buy reads them, for the purchase and the haggle alike, where the character
        `actor_id` stands: None when they buy none; else (the mount of the stable there they name, or None; the stable's offers; the
        stable's city, or ''; the words). The line is read only when the step names no ware or item (purchase_words)."""
        where = self.player_of(actor_id).location
        words = self.purchase_words(ware, item, text).lower()
        offers = self.stable_stock(where)
        named = mounts.find([m for m, _ in offers], words)
        if not named and not mounts.WORDS.search(f"{ware} {item}"):
            return None
        return named, offers, mounts.stable_town(self.world, where), words

    def mount_buy(self, intent, text: str, *, promised=None) -> bool:
        """Buying a mount at a city stable. True if the purchase was about a mount."""
        asked = self.mount_asked(self.acting, intent.ware, intent.item, text)
        if asked is None:
            return False
        named, offers, town, words = asked
        everything = list(mounts.CATALOG.values())
        if not town:
            if mounts.find(everything, words) or mounts.WORDS.search(f"{intent.ware} {intent.item}"):
                self.refuse(self.MOUNTS_AWAY)
                return True
            return False
        self.halted = True
        if not named:
            wanted = mounts.find(everything, words)
            if wanted:
                console.note(f"The stable here has no {wanted['name'].split(' ', 1)[-1]} for sale.")
            self.show_stable()
            return True
        mount, price = next((m, p) for m, p in offers if m["id"] == named["id"])
        if self.one_only(intent):                                     # (f646)
            return True
        customer = self.player_of(self.acting)
        c = customer.character
        if promised is not None:
            if (promised.actor, promised.place, promised.seller, promised.kind, promised.key, promised.count) != (
                    self.acting, customer.location, "stable:" + customer.location, "mount", mount["id"], 1):
                return False
            price = promised.total
        before = c.coins
        result = mounts.buy(customer, c, mount, price)
        if result == "short":
            console.note(f"{cap_first(mount['name'])} costs {money.words(price)}; you have {money.words(c.coins)}.")
        elif result:
            console.note(result)
        else:
            self.use_barter()
            self.store.save_player(self.player)
            console.note(f"You pay {money.fmt(price)} and lead away {mount['name']}. "
                         f"{'You ride it now. ' if self.player.mount == mount['id'] else 'Say #mount to choose which you ride. '}"
                         f"Purse: {money.fmt(c.coins)}")
            if inventory.RULES["bind_typed_trades"]:
                fulfillment = f"You lead away {mount['name']}."
                if customer.mount == mount["id"]:
                    fulfillment += " You ride it now."
                self.narrate(trade_narration.purchase("the stablemaster", mount["name"], before - c.coins, fulfillment), text)
            else:
                self.narrate(f"The player pays a stablemaster for {mount['name']} and takes the reins. "
                             "Describe the animal and the first moments in the saddle.", text)
            self.halted = False
        return True
