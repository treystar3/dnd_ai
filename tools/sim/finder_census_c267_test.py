"""(c267) An existing item finder may disappear only when its callers move to the shared resolver."""
import ast
from collections import Counter
from importlib.util import resolve_name
from pathlib import Path

from game_files import ROOT, game_files

CENSUS = 60        # (c273) Discard shares drop's choice, including the two loose-object lookups.
MODULE_FINDERS = {"engine.inventory": {"find", "take", "select_lot"},
                  "engine.equipment": {"find"}, "engine.objects": {"find"}}
METHOD_FINDERS = {"find_key", "carried_named", "named_loose_lot", "ware_asked", "lot_for_action", "sale_selection", "handin_stock"}
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def scope_nodes(body):
    for node in body:
        yield node
        if isinstance(node, COMPREHENSIONS):
            continue
        children = ast.iter_child_nodes(node)
        if isinstance(node, SCOPES):
            # (c267) Defaults and decorators run here; the nested body binds its own names.
            nested_body = set(node.body) if isinstance(node.body, list) else {node.body}
            children = (child for child in children if child not in nested_body)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
            # (c267) A lookup on the right may still use the name being rebound on the left.
            children = sorted(children, key=lambda child: child is not node.value)
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            children = (node.iter, node.target, *node.body, *node.orelse)
        yield from scope_nodes(children)


def finder_calls(source, filename):
    path = Path(filename)
    package = ".".join(path.parent.parts)
    own_module = ".".join(path.with_suffix("").parts).removesuffix(".__init__")
    hits = []

    def scan(scope, inherited):
        aliases = inherited.copy()
        if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            for arg in ast.iter_child_nodes(scope.args):
                if isinstance(arg, ast.arg):
                    aliases.pop(arg.arg, None)
        nested = []
        if isinstance(scope, COMPREHENSIONS):
            # (c267) Each iterable is read before its target is bound inside the comprehension.
            body = []
            for loop in scope.generators:
                body.extend((loop.iter, loop.target, *loop.ifs))
            body.extend((scope.key, scope.value) if isinstance(scope, ast.DictComp) else (scope.elt,))
        else:
            body = scope.body if isinstance(scope.body, list) else [scope.body]
        for node in scope_nodes(body):
            if isinstance(node, COMPREHENSIONS):
                scan(node, aliases)
            elif isinstance(node, SCOPES):
                nested.append(node)
            elif isinstance(node, ast.ImportFrom):
                module = resolve_name("." * node.level + (node.module or ""), package)
                for name in node.names:
                    aliases[name.asname or name.name] = module + "." + name.name
            elif isinstance(node, ast.Import):
                for name in node.names:
                    root = name.name.split(".")[0]
                    aliases[name.asname or root] = name.name if name.asname else root
            elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                aliases.pop(node.id, None)
            elif isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Attribute) and func.attr in METHOD_FINDERS:
                    hits.append((node.lineno, "." + func.attr))
                elif isinstance(func, (ast.Name, ast.Attribute)):
                    receiver, dot, suffix = ast.unparse(func).partition(".")
                    qualified = aliases.get(receiver, "") + dot + suffix
                    module, _, name = qualified.rpartition(".")
                    if module != own_module and name in MODULE_FINDERS.get(module, ()):
                        hits.append((node.lineno, qualified))
        for child in nested:
            scan(child, inherited if isinstance(scope, ast.ClassDef) else aliases)

    scan(ast.parse(source, filename=filename), {})
    return sorted(hits)


def main():
    sample = """from engine import inventory as bag
import engine.equipment as kit
import engine.objects
bag.find([], 'torch')
kit.find(None, 'sword')
engine.objects.find([], 'cup')
world.ware_asked('iron')
other.find('torch')
bag.ground_items(None, 0)
"""
    assert finder_calls(sample, "<sample>") == [(4, "engine.inventory.find"), (5, "engine.equipment.find"),
                                               (6, "engine.objects.find"), (7, ".ware_asked")]
    shared = """from engine.inventory import select_lot as select
from engine import inventory as pack
select([], 'torch')
pack.select_lot([], 'torch')
"""
    assert finder_calls(shared, "<sample>") == [(3, "engine.inventory.select_lot"), (4, "engine.inventory.select_lot")]
    scoped = """from engine import equipment as kit
def use_pack(bag):
    from . import inventory as stock
    return stock.take(bag, 'torch')
def use_props(here):
    from engine import objects as stock
    return stock.find(here, 'cup')
def use_text(kit):
    return kit.find('iron')
"""
    assert finder_calls(scoped, "engine/features.py") == [(4, "engine.inventory.take"), (7, "engine.objects.find")]
    assert finder_calls(scoped, "engine/inventory.py") == [(7, "engine.objects.find")]
    comprehension = """from engine import inventory as stock
indices = [stock.find('t') for stock in labels]
bag = [item for stock in stock.find(bags, 'sack') for item in stock]
stock.take(bag, 'torch')
"""
    assert finder_calls(comprehension, "scenes/example.py") == [(3, "engine.inventory.find"), (4, "engine.inventory.take")]
    rebound = """from engine import inventory as pack
selected = pack = pack.find(bag, 'torch')
from engine import objects as props
for props in [props.find(here, 'cup')]:
    props.find('stamp')
"""
    assert finder_calls(rebound, "scenes/example.py") == [(2, "engine.inventory.find"), (4, "engine.objects.find")]
    hits = []
    for path in game_files():
        if path == Path("engine/holding.py"):
            continue
        source = (ROOT / path).read_text(encoding="utf-8")
        hits.extend((path.as_posix(), line, name) for line, name in finder_calls(source, str(path)))
    by_file = Counter(path for path, _, _ in hits)
    assert len(hits) == CENSUS, (f"Expected {CENSUS} finder calls, found {len(hits)}.\n"
                                 + "\n".join(f"{path}:{line} {name}" for path, line, name in hits))
    print(f"ok   {len(hits)} existing finder calls across {len(by_file)} game files")


if __name__ == "__main__":
    main()
