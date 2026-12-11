"""The gear pane: what you wear, what you carry that could be worn, and buttons to swap them."""

from contextlib import contextmanager

from core.typed import disguise_choice
from engine import equipment, items, public_identity, sets
from ui import console

SLOT_LABEL = {"main_hand": "Main hand", "off_hand": "Off hand", "head": "Head", "body": "Body", "hands": "Hands",
              "feet": "Feet", "neck": "Neck", "ring_1": "Ring", "ring_2": "Ring"}


class GearActions:

    def can_choose_disguise(self) -> bool:
        return self.owns(public_identity.KEY)

    @contextmanager
    def outfit_change(self, actor_id):
        """(c122) Save a visible change of identity alongside the outfit that caused it."""
        state = self.player_of(actor_id)
        before = public_identity.visible_ref(state, actor_id)
        yield state
        if before != public_identity.visible_ref(state, actor_id):
            for witness in public_identity.observe_change(state, actor_id, before, self.watchers(None)):
                self.store.save_npc(witness)
            if self.partner and not public_identity.linked(self.partner, actor_id):
                self.end_conversation()
            if self.store.load_invitations():
                self.refresh_present(assign=False)
        self.store.save_player(state, actor_id)

    def disguise_command(self, text: str) -> None:
        who = self.acting
        state = self.player_of(who)
        choice = disguise_choice(text)
        bound = False
        if choice:
            worn = state.character.equipment.get(choice[1].lower())
            if worn is not None and (choice[2] is None or worn.uid == choice[2]):
                with self.outfit_change(who):
                    bound = public_identity.bind(state, who, worn, choice[3])
                if bound:
                    with console.scope("#gear"):
                        console.panel("gear", self.gear_data())
        console.action_result(self.disguise_status(state) or console.DISGUISE_COMMAND,
                              facts={"disguise_bound": bound, "refused": not bound})

    def disguise_status(self, state) -> str:
        persona = state.public_persona
        if persona is None:
            return ""
        char = state.character
        if public_identity.visible_ref(state, self.acting) == public_identity.alias_ref(self.acting):
            worn = next(i for i in char.equipment.values() if i.base == persona.disguise)
            return f"In disguise as {persona.name} ({items.display_name(worn)}).  #unequip {equipment.slot_of(char, worn)}"
        for index, item in enumerate(char.inventory, 1):
            if item.base == persona.disguise and equipment.check(char, item) is None:
                return f"In plain clothes. Wear {items.display_name(item)} to return as {persona.name}.  #equip {index}"
        look = items.CATALOG.get(persona.disguise)
        return f"In plain clothes. Disguise for {persona.name} ({look.name if look else persona.disguise})."

    def gear_row(self, item) -> dict:
        return {"uid": item.uid, "name": items.display_name(item), "detail": items.summary(item), "rarity": item.rarity,
                "legendary": item.rarity == "legendary"}

    def gear_equip_selection(self, character, item) -> str:
        # (c141) A comparison names every slot this piece would displace, including a second hand.
        expected = " ".join(f"{slot}:{character.equipment[slot].uid if slot in character.equipment else ''}"
                            for slot in equipment.displaced_slots(character, item))
        return f"#gearequip {item.uid} {expected}"

    def gear_compare(self, item) -> list[list[str]]:
        """Lines for the hover: what this would replace and how the numbers change."""
        c = self.player_of(self.acting).character
        b = items.base_of(item)
        slot = equipment._target_slot(c, item)
        worn = c.equipment.get(slot)
        lines = [["h", f"{SLOT_LABEL.get(slot, slot)}: " + (f"replaces {items.display_name(worn)}" if worn else "empty slot")]]
        word = "damage" if b.is_weapon else "ward" if b.ward else "armor" if b.base else ""
        if word:
            new, old = items.value(item), items.value(worn) if worn else 0
            if worn and items.base_of(worn).is_weapon != b.is_weapon:
                old = 0
            diff = new - old
            lines.append(["up" if diff > 0 else "down" if diff < 0 else "", f"{word}: {old} → {new} ({'+' if diff >= 0 else ''}{diff})"])
        if b.hands == 2 and c.equipment.get("off_hand"):
            lines.append(["down", f"puts away your {items.display_name(c.equipment['off_hand'])}"])
        lines.append(["", "This: " + items.summary(item)])
        if worn:
            lines.append(["dim", "Now: " + items.summary(worn)])
        return lines

    def gear_data(self) -> dict:
        state = self.player_of(self.acting)
        c = state.character
        slots = [{"slot": s, "label": SLOT_LABEL[s], "item": self.gear_row(c.equipment[s]) if s in c.equipment else None, "note": ""}
                 for s in items.SLOTS]
        for row in slots:
            if row["item"]:
                row["unequip_command"] = f"#gearunequip {row['slot']} {row['item']['uid']}"
        if equipment.two_handed_equipped(c):
            for row in slots:
                if row["slot"] == "off_hand" and not row["item"]:
                    row["note"] = f"held with both hands: {items.display_name(c.equipment['main_hand'])}"
        carried = []
        for item in c.inventory:
            if item.good or items.base_of(item).slot == "none":
                continue
            problem = equipment.check(c, item)
            row = self.gear_row(item)
            row.update(ok=problem is None, reason=problem or "", compare=self.gear_compare(item), equip_command=self.gear_equip_selection(c, item))
            carried.append(row)
        data = {"slots": slots, "carried": carried, "sets": sets.summary(c.equipment)}
        if self.can_choose_disguise():
            if state.public_persona:
                data["disguise_status"] = self.disguise_status(state)
            else:
                for row in slots:
                    if public_identity.wearable(c.equipment.get(row["slot"])):
                        row["can_disguise"] = True
        return data

    def show_gear(self) -> None:
        data = self.gear_data()
        if console.panel("gear", data):
            return
        if data.get("disguise_status"):
            console.note(data["disguise_status"])
        elif any(s.get("can_disguise") for s in data["slots"]):
            console.note(console.DISGUISE_COMMAND)
        for s in data["slots"]:
            it = s["item"]
            console.note(f"  {s['label']:<10} " + (f"{it['name']} - {it['detail']}" if it else (f"-- ({s['note']})" if s["note"] else "--")))
        if data["carried"]:
            console.note("Carried gear:")
            for x in data["carried"]:
                console.note(f"  {x['name']} - {x['detail']}" + ("" if x["ok"] else f"  [{x['reason']}]"))
        console.note("  #equip <name or number>   #unequip <slot or name>")

    def gear_click(self, text: str) -> None:
        """Check the worn items named by the row before applying its swap."""
        parts = text.split()
        with self.outfit_change(self.acting) as state:
            c = state.character
            if parts[0].lower() == "#gearequip" and len(parts) >= 2:
                item = next((i for i in c.inventory if i.uid == parts[1]), None)
                if item and len(parts) > 2 and text != self.gear_equip_selection(c, item):
                    console.action_result("That choice is no longer available.", facts={"refused": True})
                else:
                    console.action_result(equipment.equip(c, item) if item else "You no longer carry that.")
            elif parts[0].lower() == "#gearunequip" and len(parts) >= 2:
                worn = c.equipment.get(parts[1])
                if len(parts) > 2 and (len(parts) != 3 or not worn or worn.uid != parts[2]):
                    console.action_result("That choice is no longer available.", facts={"refused": True})
                else:
                    console.action_result(equipment.unequip(c, parts[1]))
        with console.scope("#gear"):
            self.show_gear()
