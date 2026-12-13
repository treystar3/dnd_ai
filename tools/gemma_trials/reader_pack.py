# Changes
# 2026-12-12 18:39 -0800 | codex | Freeze the scrubbed world-reader requests, owner keys, exact scorer and two adapter files for the remote measurements.
# 2026-12-12 18:45 -0800 | codex | Add current main's ActionPlan request with reconstructed 240-character recent history and adapter paths used by the pod launcher.
# 2026-12-12 18:55 -0800 | codex | Include the c311 scorer and provide a small code-only update for pods that already have the frozen inputs.
"""Build the remote reader input archive. This script performs no inference."""
import argparse
import hashlib
import io
import json
import os
import sys
import tarfile
from pathlib import Path


T2_SHA = '1d7b3ea653a25358ee71a804bb30416a714b51dd269a95c7b1bd1affba5675e5'
P_SHA = 'e131fc3aaca1fa7074142959dba81e0212082603ec0d845788aee9942e70f0a3'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def slim_key(row):
    # The historical scorer uses presence only for the condition, timing and speech fields.
    def steps(group):
        result = []
        for step in group:
            fields = {k: step[k] for k in ('mode', 'kind', 'roles', 'amount', 'excluding')}
            fields.update({k: bool(step[k]) for k in ('condition', 'when', 'speech')})
            result.append(fields)
        return result
    return {'steps': steps(row['steps']), 'open': [steps(group) for group in row.get('open') or []]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--evidence', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--game', type=Path)
    parser.add_argument('--confidence-tool', type=Path)
    parser.add_argument('--update-v2', action='store_true', help='Only pack the three changed files for a previously extracted joint main/T2 archive.')
    args = parser.parse_args()
    game = args.game or args.evidence.parent / 'dnd_ai'
    earlier = args.evidence / '2026-12-09_reader_answer' / 'bench'
    candidates = args.evidence / '2026-12-09_reader_candidates'
    sources = candidates / 'sets' / 'human_test'
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(game), str(earlier), str(candidates / 'tools')]
    import bench2
    from llm import gbnf
    from llm import llama, sampling
    from llm.contracts import ActionPlan
    from engine.candidates import I
    from scenes import world_prompts

    # The archived T5 experiment used the original RECENT, with no extra page enrichments.
    for name in ('PAGE_CREATURES', 'PAGE_NAMED', 'RECENT_EMPTY'):
        os.environ.pop(name, None)
    def read(name):
        return json.loads((sources / name).read_bytes())
    scenes, lines = read('scenes.json'), read('lines.json')
    before = read('key_final_before_disputes.json')
    amended = read('key_final.json')
    recent = read('main_recent.json')
    main_schema = ActionPlan.model_json_schema()
    main_sampling = sampling.resolve('interpret_action', 0.2).at(0).resolved()
    if I['recent_inputs']['excerpt_chars'] != 240 or I['plan_answer_tokens'] != 3200:
        raise SystemExit('The current main reader no longer matches the frozen history and answer budget.')
    rows = []
    for line in lines:
        scene = scenes[line['scene']]
        if line.get('layout', scene.get('layout')) != 'world':
            continue
        rid = line['id']
        codes = scene['codes']
        schema = bench2.fr.schema_rich(codes)
        turns = [{k: v for k, v in turn.items() if k != 'decisions'} for turn in recent[line['scene']]['cut']]
        main_user = (bench2.facts_of(scene['page']) + '\n' + world_prompts.recent_section(turns)
                     + '\n' + f'PLAYER TYPED: "{line["text"]}"')
        rows.append({
            'id': rid, 'long': len(line['text'].split()) >= 5,
            'messages': bench2.messages_for('T5', scene, line['text']),
            'main_messages': [{'role': 'system', 'content': world_prompts.INTERPRET_SYSTEM},
                              {'role': 'user', 'content': main_user}],
            'grammar': gbnf.grammar(schema), 'schema': schema,
            'codes': {k: {'kind': v.get('kind'), 'seller': v.get('seller'), 'id': v.get('id'), 'name': v.get('name'),
                          'text': 'Here' if str(v.get('text', '')).startswith('Here') else ''}
                      for k, v in codes.items()},
            'before': slim_key(before[rid]), 'amended': slim_key(amended[rid]),
        })
    if len(rows) != 63 or len({r['id'] for r in rows}) != 63 or sum(r['long'] for r in rows) != 31:
        raise SystemExit('The frozen world set must contain 63 distinct IDs, including 31 five-word-or-longer lines.')
    payload = compact({'version': 2, 'sampling': {'temperature': 0.2, **bench2.fr.SAMPLING}, 'answer_tokens': 700,
                       'main_sampling': {k: main_sampling[k] for k in llama.SAMPLER_KEYS},
                       'main_answer_tokens': I['plan_answer_tokens'], 'main_schema': main_schema,
                       'main_grammar': llama.grammar_of(main_schema), 'rows': rows})
    frozen_sha = digest(payload)
    files = {'reader/frozen.json': payload, 'reader_measure.py': Path(__file__).with_name('reader_measure.py').read_bytes()}
    for path in (earlier / 'fr.py', earlier / 'adapt_saved.py', candidates / 'tools/bench2.py', candidates / 'tools/fold.py'):
        files['reader/scorer/' + path.name] = path.read_bytes()
    tool = args.confidence_tool or args.evidence.parent / 'dnd_ai-wt' / 'gemma-tuning-trials' / 'tools' / 'gemma_confidence.py'
    files['reader/scorer/gemma_confidence.py'] = tool.read_bytes()
    for name, checksum in (('T2', T2_SHA), ('P', P_SHA)):
        value = (candidates / 'train' / 'adapters' / name / (name + '.gguf')).read_bytes()
        if digest(value) != checksum:
            raise SystemExit('Adapter checksum failed for ' + name)
        files['adapters/' + name + '.gguf'] = value
    manifest = {'world': 63, 'long': 31, 'request_set_sha256': frozen_sha,
                'sha256': {name: digest(data) for name, data in files.items()},
                'source_sha256': {name: digest((sources / name).read_bytes()) for name in
                                  ('lines.json', 'scenes.json', 'main_recent.json', 'key_final_before_disputes.json', 'key_final.json')},
                'gbnf_sha256': digest((game / 'llm/gbnf.py').read_bytes())}
    files['reader/manifest.json'] = compact(manifest)
    if args.update_v2:
        files = {k: files[k] for k in ('reader_measure.py', 'reader/scorer/gemma_confidence.py', 'reader/manifest.json')}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_name(args.output.name + '.partial')
    with tarfile.open(temp, 'w:gz', compresslevel=3) as archive:
        for name, data in files.items():
            item = tarfile.TarInfo(name)
            item.mode = 0o600
            item.size = len(data)
            archive.addfile(item, io.BytesIO(data))
        for adapter in (() if args.update_v2 else ('T2', 'P')):
            link = tarfile.TarInfo(adapter + '.gguf')
            link.type = tarfile.LNKTYPE
            link.linkname = 'adapters/' + adapter + '.gguf'
            link.mode = 0o600
            archive.addfile(link)
    temp.replace(args.output)
    print(json.dumps({'archive': str(args.output), 'world': 63, 'long': 31, 'request_set_sha256': frozen_sha}))


if __name__ == '__main__':
    main()
