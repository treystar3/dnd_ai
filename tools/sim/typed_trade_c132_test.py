"""A typed purchase binds the whole line to one independently listed lot."""
from dataclasses import replace
import sys

sys.path.insert(0, ".")
from engine import typed_trade as trade


failed = []


def check(label, result):
    print(("PASS " if result else "FAIL ") + label)
    if not result:
        failed.append(label)


def listing(key, name, price, available=None):
    return trade.Listing("rill", "inn", "hollis", "ware", key, price, available,
                         trade.item_names(key, name), ("Hollis", "the innkeeper"))


def read(text, stock):
    return trade.read_trade(text, stock)


meal = listing("meal", "a hot meal", 15)
ale = listing("ale", "a mug of ale", 5)
torch = listing("torch", "a torch", 8, 3)
wine = listing("wine", "a jar of wine", 25, 2)
shell = replace(torch, kind="stock", key="held12", names=trade.item_names("", "Mother's Shell"), available=1)
stock = (meal, ale, torch, wine, shell)
for line, item, count in (
        (" I buy the meal. ", meal, 1), ("I order a meal, please.", meal, 1), ("I would like to buy a meal.", meal, 1),
        ("Two ales", ale, 2), ("I buy 2 mugs of ale.", ale, 2),
        ("I’ll buy two jars of wine from the innkeeper.", wine, 2),
        ("Buy three torches from Hollis", torch, 3), ("I buy Mother’s Shell.", shell, 1)):
    decision = read(line, stock)
    terms = decision.quote
    check(line, decision.kind == "buy" and terms == trade.Quote(
        item.actor, item.place, item.seller, item.kind, item.key, count, item.unit_price)
        and terms.total == count * item.unit_price)

for line in ("I buy the meal only if she includes a room", "I buy the meal unless she wants the silver up front",
             "The captain insists that I buy the meal.", "I buy the meal? ", "Could I buy the meal?",
             "I buy the meal\nand torch.", 'She says, "I buy the meal."', "I buy the meal and a torch",
             "I buy the meal; I'll take a torch too", "I never said I'd buy the meal", "I want to buy the meal",
             "Buy three torches later", "I buy the meal from the smith", "I buy two torches or three",
             "I buy four torches", "I buy torches", "I buy 0 torches", "Buy 1000 meals", "Torch",
             "I order a meal, please, once I've checked the price", "I would like to buy a meal on credit",
             "I buy two Mother's Shells", "I will think about it", "I accept, if it includes breakfast"):
    check("no authorization: " + line, not read(line, stock).kind)

other = replace(torch, seller="roba", seller_names=("Roba",))
check("unaddressed duplicate listing", not read("buy the torch", (*stock, other)).kind)
check("explicit seller resolves duplicate listing", read("buy the torch from Roba", (*stock, other)).quote.seller == "roba")
check("acting speaker's stock cannot hide an ambiguous name", not read("buy the torch", (*stock, replace(other, available=0))).kind)
check("conflicting listings for one seller", not read("buy the torch", (*stock, replace(torch, key="beeswax_torch"))).kind)
check("unknown recipient cannot pick one listing", not read("buy the torch from a stranger", (*stock, other)).kind)

for line in ("How much for two torches?", "What is the price of two torches?", "How much are two torches?",
             "What do two torches cost?"):
    decision = read(line, stock)
    check("inquiry: " + line, decision.kind == "ask" and decision.quote.count == 2 and decision.quote.total == 16)
for line in ("I offer two silver for three torches", "I’ll take three torches for two silver"):
    decision = read(line, stock)
    proposal = decision.proposal
    check("offer only: " + line, decision.kind == "offer" and decision.quote is None and proposal == trade.Proposal(
        torch.actor, torch.place, torch.seller, torch.kind, torch.key, 3, 200))
for line in ("I'll buy the wine for one copper", "One copper for the wine?", "Would you take one copper for the wine?"):
    decision = read(line, stock)
    check("opening offer: " + line, decision.kind == "offer" and decision.quote is None and decision.proposal == trade.Proposal(
        wine.actor, wine.place, wine.seller, wine.kind, wine.key, 1, 1))
for line in ("I offer six copper for the meal, if it comes hot", "I buy the meal for two silver and breakfast",
             "I offer two silver each for three torches", "I buy three torches for up to two silver"):
    check("qualified offer cannot set a price", not read(line, stock).kind)

quote = read("How much for two torches?", stock).quote
other_quote = replace(quote, seller="roba")
here = {"actor": torch.actor, "place": torch.place}
check("explicit assent alone has no terms", read("I accept.", stock) == trade.TradeRead("accept"))
check("accepting the price refers to the existing quote", trade.accept_trade("I accept the price.", [quote], stock, **here) == quote)
check("a free-standing yes cannot settle", trade.accept_trade("Yes", [], stock, **here) is None)
check("skip catalog work for unrelated conversation", not trade.trade_form("Do you know the way to Parth?"))
check("follow-up alone cannot create terms", not trade.trade_form("What do you say?"))
check("surface filter includes every trial form", all(trade.trade_form(line) for line in
      ("I buy a meal", "two ales", "I accept", "one copper for the wine?", "How much for the torch?")))
check("one open quote here", trade.accept_trade("Yes.", [quote], stock, **here) == quote)
check("the actor and addressee agree", trade.accept_trade("I'll take it", [quote], stock, speaker="hollis", **here) == quote)
check("ambiguous quotes", trade.accept_trade("Yes", [quote, other_quote], (*stock, other), **here) is None)
check("explicit speaker selects only their quote",
      trade.accept_trade("I accept the offer.", [quote, other_quote], (*stock, other), speaker="roba", **here) == other_quote)
check("intervening speaker", trade.accept_trade("Yes.", [quote], stock, speaker="roba", **here) is None)
check("other character", trade.accept_trade("Yes.", [quote], stock, actor="other", place="inn") is None)
check("other place", trade.accept_trade("Yes.", [quote], stock, actor="rill", place="square") is None)
for line in ("Yes?", "Yes, for half", "Yes if you bring a room", "I'll take four instead", "I accept two meals",
             "I accept at two copper", "She said yes", "How much for two torches?", "I buy a meal"):
    check("no acceptance: " + line, trade.accept_trade(line, [quote], stock, **here) is None)
for changed in (replace(torch, available=1), replace(torch, unit_price=9), replace(torch, key="lamp"),
                replace(torch, kind="stock"), replace(torch, actor="other"), replace(torch, seller="roba"),
                replace(torch, place="square")):
    check("changed terms: " + repr(changed),
          not trade.live_quote(quote, [changed]) and trade.accept_trade("I accept", [quote], [changed], **here) is None)
check("absent trader", not trade.live_quote(quote, []))
check("remaining stock covers the exact count", trade.live_quote(quote, [replace(torch, available=2)]))
check("zero-price quote can be current", trade.live_quote(replace(quote, unit_price=0), [replace(torch, unit_price=0)]))
check("nonpositive quantity cannot validate", not trade.live_quote(replace(quote, count=0), [torch]))
check("an offer cannot become an engine quote", not trade.live_quote(read("I offer a silver for the torch", stock).proposal, stock))
check("huge digit count fails closed", not read("I buy " + "9" * 5000 + " meals", stock).kind)
sys.exit(bool(failed))
