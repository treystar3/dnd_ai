"""(f1128) What the mentor says to look for, said back, is the search for it: tracks where the ground is soft, fur caught on a branch, by one sign or a
heap of them. Signs on somebody's things are none."""
from maren_day import check, finish
from engine import encounters
from world.loader import authored

w = authored()
for quarry in ("wolf", "boar"):
    for thing in ("tracks where the ground is soft", "prints where the mud is wet", "fur caught on the bark", "fur on the branches", "hair snagged in the bushes", "tufts of fur", "a trail of blood", "tracks by the creek",
                  "tracks along the riverbank", "scratch marks on the birches", "droppings under the ferns", "prints between the roots", "a tuft of hair"):
        check(f"1. {quarry}: {thing!r}", encounters.signs_of(w, thing, quarry))
    for thing in ("blood on the sword", "fur on her cloak", "hair on my sleeve", "scratches on the shield", "tracks where Dov walked", "blood on the bandages", "a trail of coins", "tufts of deer fur", "tracks of the wagon"):
        check(f"...{quarry}: not {thing!r}", not encounters.signs_of(w, thing, quarry))
for many, one in (("branches", "branch"), ("bushes", "bush"), ("foxes", "fox"), ("wolves", "wolf"), ("horses", "horse"), ("berries", "berry"), ("tracks", "track"), ("moss", "moss")):
    check(f"2. {many} is {one}", encounters.singular(many) == one, encounters.singular(many))
finish()
