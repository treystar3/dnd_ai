"""(f1171) A person written in data tells of nobody that nothing handed to them holds. A test player spoke of his one apprentice, and she had had one of
her own, who "tried to be a hero and ended up in the dirt"; asked whom she first took out, she told of a weaver. Nothing written says so.
Run: python tools/sim/of_a_stranger_1171_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
import maren_day as m                                                                                        # noqa: E402
from maren_day import HER, check                                                                             # noqa: E402
from npc import authored, unasked                                                                            # noqa: E402

LEW = "I've only ever had the one apprentice myself. First morning I must have told him a hundred times. He dropped a whole tray."
for words, handed, talk, wrong in (
        ("Mine didn't last a month. He was fast, but he had no sense of the weight of a blade.", "", LEW, True),
        ("One is enough to keep you busy. He was a clumsy one. Nearly lost a thumb to a wolf.", "", LEW, True),
        ("I remember him freezing. He didn't move, just stared.", "", "What do you remember about the first person you took out?", True),
        ("She was terrified of the dark, and she kept her lantern lit.", "", "Who was the worst you ever took along?", True),
        ("Was he any good? He sounds like a handful.", "", LEW, False),
        ("He dropped it, and you still kept him on.", "", LEW, False),
        ("She knew you were there.", "", "do you think she heard any of it", False),
        ("Dov had it the wrong way up. He was sure of it.", "Dov has the map, and he cannot read it.", "Who has the map?", False),
        ("She sang all day, badly. She was half my size.", "Ansa Pike taught her this work.", "Who taught you?", False),
        ("She wanted two packs carried, and she paid me for one.", "Then a woman came through who wanted two packs carried.", "How did you start?", False)):
    got = authored.of_a_stranger(HER, words, handed, talk)
    check(f"1. {'nobody she was handed did that' if wrong else 'said as it may be'}: {words}", bool(got) == wrong, got)
check("1b. of a beast the line names she may tell", not authored.of_a_stranger(HER, "He got me in the ribs. He went down hard.", "", "Did the troll hurt you?", "Did the troll hurt you?"))      # (f1180)
for words, wrong in (("I had a kid last spring who wouldn't let go of the sword.", False), ("I had two kids follow me out of Parth once.", False), ("I've a child's knife somewhere.", False), ("I have a name for my kid too.", True), ("I had a son.", True)):
    check(f"1c. {'a child of hers, whom nothing gives her' if wrong else 'no child of hers'}: {words}", bool(authored.own_kin(HER, words)) == wrong, authored.own_kin(HER, words))
check("2. nobody the world made is held to it", not authored.of_a_stranger("nobody", "He was fast.", "", ""))
check("3. what is asked for again says what is wrong", authored.of_a_stranger(HER, "He was fast.", "", LEW) == [unasked.U["no_stranger"]])

m.finish()
