# Twelve plays on the real model, 2026-12-26, before anything of f1054 to f1059

Gemma 4 12B on an RTX 4090 in the cloud, the game at main 78dedfb (its code for Maren is the same at cd315f95).

- Twelve new games. `base1` was typed by hand (a warrior). The other eleven were typed by `route.py`, an earlier form of `play/route2.py`: the same way through the first hour
  in five tempers (warm, curious, gruff, joking, terse), the seed and the class given: b0 curious mage 22, b0 gruff ranger 24, b0 warm
  warrior 21, b1 curious mage 32, b1 gruff ranger 34, b1 joker bard 33, b1 terse priest 35, b1 warm monk 36, b1 warm warrior 31, k1 curious
  mage 52, k1 warm warrior 51.
- `counts.py` finds every figure docs/design/87 gives of them: `python3 -I counts.py .`
- Five more were taken up again from kept saves and are not here, nor are the game's own logs: `counts.py` leaves out what it finds only in those.
