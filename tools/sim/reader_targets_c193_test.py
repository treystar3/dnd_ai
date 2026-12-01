"""(c193) Supervision follows the game's wire format regardless of the reviewer's JSON layout."""
import json
import sys
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm.outcome_reader import contract
from tools import reader_train as trainer


class Codepoints:
    all_special_ids = [0x110000]

    def apply_chat_template(self, messages, **settings):
        return messages[-1]["content"]

    def encode(self, text, *, add_special_tokens):
        return self.all_special_ids.copy() if text in trainer.TURN_END.values() else list(map(ord, text))

    def decode(self, ids, **settings):
        return "".join(map(chr, ids))

    def get_vocab(self):
        return dict.fromkeys(trainer.TURN_END.values(), self.all_special_ids[0])


def deed(words, effect):
    return dict(price_words="", condition="", amount=0, listener="", target="", who="self",
                timing="now", effect=effect, words=words)


deeds = [deed('Inspect the "écho" sign\x7f\ufffd.', "inspect"), deed("Then ask for directions.", "directions")]
reviewed = {"deeds": deeds}
messages = [{"role": "system", "content": "Read the current turn."},
            {"role": "user", "content": " ".join(item["words"] for item in deeds)}]
case = dict(id="signpost", family="directions", reviewed_by="second reader", split="train",
            messages=messages, expected=reviewed)
schema = contract({}).model_json_schema()
field_order = list(schema["$defs"]["OutcomeDeed"]["properties"])
tokenizer = Codepoints()
for family in trainer.TURN_END:
    rows, descriptions = trainer.prepare([case], tokenizer, family, 2048)
    prompt = trainer.prompt_ids(tokenizer, messages)
    labels = rows[0]["labels"]
    assert labels[:len(prompt)] == [-100] * len(prompt)
    target = labels[len(prompt):]
    assert target[-1:] == tokenizer.all_special_ids and target == rows[0]["input_ids"][len(prompt):]
    text = tokenizer.decode(target[:-1])
    supervision = json.loads(text)
    assert all(list(item) == field_order for item in supervision["deeds"]), "deed keys violate runtime grammar"
    assert supervision == reviewed and not any(char in text for char in ("\x7f", "\ufffd"))
    reordered = {"deeds": [dict(sorted(item.items())) for item in deeds]}
    same_rows, same_info = trainer.prepare([dict(case, expected=reordered)], tokenizer, family, 2048)
    assert same_rows == rows and same_info == descriptions
    assert trainer.digest(reviewed) == trainer.digest(reordered)

long_case = dict(case, messages=[messages[0], {"role": "user", "content": "x" * 1700}],
                 expected={"deeds": [deed("x" * 1700, "inspect")]})
try:
    trainer.prepare([long_case], tokenizer, "granite", 4096)
except ValueError as error:
    assert "output budget" in str(error), error
else:
    raise AssertionError("grammar-legal target exceeds the runtime output budget")

class LossyTokenizer(Codepoints):
    def decode(self, ids, **settings):
        return super().decode(ids, **settings).replace("é", "e")


try:
    trainer.prepare([case], LossyTokenizer(), "gemma", 2048)
except ValueError as error:
    assert "tokenizer changes the reviewed answer" in str(error)
else:
    raise AssertionError("the supervised tokens silently changed quoted player words")

with TemporaryDirectory() as tmp:
    base = Path(tmp) / "base"
    base.mkdir()
    (base / "config.json").write_text("{}", encoding="utf8")
    # An ordinary token found only in the prompt exceeds this checkpoint's embedding table.
    prompt = json.dumps({"scene": {"here": "雪"}, "player": "test"}, ensure_ascii=False)
    ordinary = dict(case, messages=[messages[0], {"role": "user", "content": prompt}],
                    expected={"deeds": [deed("test", "inspect")]})
    class SmallVocab(Codepoints):
        all_special_ids = [255]

    config = SimpleNamespace(model_type="granite", get_text_config=lambda: SimpleNamespace(vocab_size=256))
    imports = SimpleNamespace(AutoConfig=SimpleNamespace(from_pretrained=lambda *a, **k: config),
                              AutoTokenizer=SimpleNamespace(from_pretrained=lambda *a, **k: SmallVocab()))
    with (patch.object(trainer, "load_cases", return_value=[ordinary]),
          patch.dict(sys.modules, {"transformers": imports}),
          patch.object(trainer, "grammar_compiler", side_effect=AssertionError("vocabulary must be checked first")),
          patch.object(trainer, "train", side_effect=AssertionError("weights must not load"))):
        try:
            trainer.main(["--cases", "unused", "--out", str(Path(tmp)/"failed"), "--family", "granite", "--model", str(base)])
        except ValueError as error:
            assert "signpost" in str(error) and "vocabulary" in str(error), error
        else:
            raise AssertionError("output was created for a mismatched model vocabulary")
        assert json.loads((Path(tmp)/"failed"/"manifest.json").read_text())["status"] == "failed"


if find_spec("xgrammar"):
    import xgrammar as xgr

    # (c193) A byte vocabulary exercises the real grammar in training environments without model weights.
    byte_vocab = [bytes([n]) for n in range(256)] + [b"<stop>"]
    compiler = xgr.GrammarCompiler(xgr.TokenizerInfo(byte_vocab, stop_token_ids=[256]))

    class Bytes(Codepoints):
        all_special_ids = [256]

        def encode(self, text, *, add_special_tokens):
            return [256] if text in trainer.TURN_END.values() else list(text.encode())

        def decode(self, ids, **settings):
            return bytes(ids).decode()

    with patch.object(trainer, "grammar_compiler", return_value=compiler):
        for amount in (10**16-1, 10**16):
            large = dict(case, expected={"deeds": [dict(deeds[0], amount=amount), deeds[1]]})
            rows, descriptions = trainer.prepare([large], Bytes(), "gemma", 2048)
            if amount == 10**16-1:
                trainer.verify_training_grammar([large], rows, descriptions, Bytes(), "gemma", vocab_size=257)
                assert len(descriptions[0]["runtime_grammar_sha256"]) == 64
            else:
                try:
                    trainer.verify_training_grammar([large], rows, descriptions, Bytes(), "gemma", vocab_size=257)
                except ValueError as error:
                    assert "signpost: runtime grammar rejects supervised token" in str(error)
                else:
                    raise AssertionError("the preflight accepted an integer the game's grammar cannot emit")

print("reader_targets_c193 ok")
