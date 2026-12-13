# Changes
# 2026-12-12 18:39 -0800 | codex | Measure the frozen 63-line T2 reader remotely with independent seeds, explicit adapter selection and owner-graded, text-free results.
# 2026-12-12 18:45 -0800 | codex | Score current main's plain and P-fitted ActionPlan separately and retain the unchanged raw GBNF for the capped-thinking comparison.
# 2026-12-12 18:55 -0800 | codex | Expose c311's opt-in probability evidence, measured coverage and owner-graded confidence bins without changing decoding when the backend omits candidates.
# 2026-12-12 18:56 -0800 | codex | Gate the long-line thinking measurement on two raw reader-grammar probes that show capped reasoning before their JSON answer.
# 2026-12-12 19:27 -0800 | codex | Distinguish Gemma thought delimiters in public answer content from other control markers.
# 2026-12-13 00:44 -0800 | codex | Request raw target probabilities on the same reader when speculative verification omits post-sampling candidates.
"""Run the historical trained full-record reader inside the inference pod."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


T2_SHA = '1d7b3ea653a25358ee71a804bb30416a714b51dd269a95c7b1bd1affba5675e5'
P_SHA = 'e131fc3aaca1fa7074142959dba81e0212082603ec0d845788aee9942e70f0a3'
MARKER = re.compile(r'<(?:\|(?:turn|channel|think|tool_call|tool_response|im_start|im_end|endoftext|start_header_id|end_header_id)\|?|(?:turn|channel|tool_call|tool_response)\||start_of_turn|end_of_turn|/?think|/?s)>', re.I)
THOUGHT_MARKER = re.compile(r'<\|channel\|?>\s*(?:thought|analysis|reasoning)\b|<channel\|>|</?think>|<\|think\|?>', re.I)
FENCE = re.compile(r'^\s*\x60{3}(?:json)?\s*(.*?)\s*\x60{3}\s*$', re.S | re.I)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def http_request(server, endpoint, payload=None):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    key = os.environ.get('MERAVIA_TRIAL_KEY')
    if key:
        headers['Authorization'] = 'Bearer ' + key
    return urllib.request.Request(server.rstrip('/') + endpoint, data=data, headers=headers)


def request(server, endpoint, payload=None):
    req = http_request(server, endpoint, payload)
    try:
        with urllib.request.urlopen(req, timeout=360) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        # Server diagnostics can quote a private prompt. Keep the status alone.
        raise RuntimeError(f'HTTP {exc.code} at {endpoint}') from None
    except (OSError, ValueError) as exc:
        raise RuntimeError(f'{type(exc).__name__} at {endpoint}') from None


def save(path, text):
    temp = path.with_name(path.name + '.partial')
    temp.write_text(text, encoding='utf-8')
    temp.replace(path)


def adapter_scales(args):
    records = request(args.server, '/lora-adapters')
    if not isinstance(records, list):
        raise RuntimeError('Expected a list from /lora-adapters.')
    entries = []
    matched = []
    target = 'T2' if args.arm.startswith('t2-') else 'P' if args.arm == 'main-p' else None
    forced_id = args.t2_id if target == 'T2' else args.p_id
    for entry in records:
        idx = int(entry['id'])
        name = str(entry.get('path') or entry.get('file') or entry.get('name') or '')
        file = Path(name)
        is_target = target is not None and (file.stem.casefold() == target.casefold() if forced_id is None else idx == forced_id)
        if is_target:
            expected = T2_SHA if target == 'T2' else P_SHA
            if not name or not file.is_file() or sha(file.read_bytes()) != expected:
                raise RuntimeError(f'Cannot verify the loaded {target} adapter file against its frozen SHA-256.')
            matched.append(idx)
        entries.append((idx, file.name))
    if target is not None and len(matched) != 1:
        raise RuntimeError(f'Expected exactly one verified {target} among the loaded adapters.')
    if len({idx for idx, _ in entries}) != len(entries):
        raise RuntimeError('Server repeated an adapter ID.')
    active = matched[0] if args.arm in ('t2-on', 'main-p') else None
    return ([{'id': idx, 'scale': float(idx == active)} for idx, _ in sorted(entries)],
            [{'id': idx, 'file': name} for idx, name in sorted(entries)])


def make_body(row, args, frozen, scales, model, seed):
    main = args.arm.startswith('main-')
    prefix = 'main_' if main else ''
    body = {'model': model, 'messages': row[prefix + 'messages'], **frozen[prefix + 'sampling'],
            'seed': seed, 'n_predict': frozen[prefix + 'answer_tokens'] + args.think_cap,
            'chat_template_kwargs': {'enable_thinking': bool(args.think_cap)},
            'id_slot': args.slot, 'cache_prompt': True, 'stream': False, 'lora': scales}
    if args.format == 'raw':
        body['grammar'] = frozen['main_grammar'] if main else row['grammar']
    else:
        body['response_format'] = {'type': 'json_schema', 'json_schema': {
            'name': 'ActionPlan' if main else 'FullReading2', 'schema': frozen['main_schema'] if main else row['schema'], 'strict': True}}
    if args.think_cap:
        body['reasoning_budget_tokens'] = args.think_cap
    return body


def thought_count(server, response, message):
    details = (response.get('usage') or {}).get('completion_tokens_details') or {}
    reasoning = message.get('reasoning_content') or message.get('reasoning') or ''
    count = details.get('reasoning_tokens')
    if isinstance(count, int) and (count > 0 or not reasoning):
        return count, 'usage'
    if not reasoning:
        return 0, 'no_reasoning_returned'
    result = request(server, '/tokenize', {'content': reasoning, 'add_special': False, 'parse_special': False})
    return len(result['tokens']), 'retokenized'


def stream_probe(server, body, field):
    endpoint = '/v1/chat/completions'
    before, content, usage = [], [], {}
    saw_visible, later, ambiguous, finish = False, False, False, None
    req = http_request(server, endpoint, dict(body, stream=True, stream_options={'include_usage': True}))
    try:
        with urllib.request.urlopen(req, timeout=360) as wire:
            for raw in wire:
                if not raw.startswith(b'data:'):
                    continue
                data = raw[len(b'data:'):].strip()
                if data == b'[DONE]':
                    break
                chunk = json.loads(data)
                usage = chunk.get('usage') or usage
                for ch in chunk.get('choices') or []:
                    delta = ch.get('delta') or {}
                    thought = delta.get('reasoning_content') or delta.get('reasoning') or ''
                    answer = delta.get('content') or ''
                    if thought:
                        ambiguous |= bool(answer.strip())
                        if saw_visible:
                            later = True
                        else:
                            before.append(thought)
                    content.append(answer)
                    saw_visible |= bool(answer.strip())
                    finish = ch.get('finish_reason') or finish
    except urllib.error.HTTPError as exc:
        return {'http_status': exc.code, 'reasoning_before_json_tokens': None, 'answered': False, 'finish': None}
    except (OSError, ValueError) as exc:
        return {'transport_error': type(exc).__name__, 'reasoning_before_json_tokens': None, 'answered': False, 'finish': None}
    thought = ''.join(before)
    n, source = thought_count(server, {'usage': usage} if not later and not ambiguous else {},
                              {'reasoning_content': thought}) if thought else (0, 'no_pre_answer_reasoning_delta')
    try:
        obj = json.loads(''.join(content))
        answered = isinstance(obj, dict) and isinstance(obj.get(field), list)
    except ValueError:
        answered = False
    return {'http_status': 200, 'reasoning_before_json_tokens': n, 'count_source': source, 'reasoning_after_visible': later,
            'ambiguous_delta_order': ambiguous, 'answered': answered, 'finish': finish}


def probe_thinking(args, model, scales, frozen):
    template = frozen['rows'][0]
    main = args.arm.startswith('main-')
    probes = ('If the clock has already struck noon, wait until morning. Otherwise look around.',
              'I inspect the clock first. If the bell is quiet, wait a minute, then inspect it again.')
    evidence = []
    for index, line in enumerate(probes):
        seed = 6501 + index
        body = make_body(template, args, frozen, scales, model, seed)
        situation = 'TIME: noon\nCURRENT PLACE: clock room\nON THE GROUND HERE: a brass clock'
        user = (situation + '\nPLAYER TYPED: "' + line + '"') if main else ('SCENE\n' + situation + '\n\nPLAYER LINE: ' + line)
        body['messages'] = [body['messages'][0], {'role': 'user', 'content': user}]
        result = stream_probe(args.server, body, 'actions' if main else 'steps')
        evidence.append(dict(result, probe=index + 1, seed=seed))
    verified = all(e['answered'] and e['finish'] == 'stop' and not e.get('reasoning_after_visible') and
                   not e.get('ambiguous_delta_order') and 0 < (e['reasoning_before_json_tokens'] or 0) <= args.think_cap
                   for e in evidence)
    return {'constraint': 'raw', 'grammar_sha256': sha(body['grammar'].encode()), 'enable_thinking': True,
            'reasoning_budget_tokens': args.think_cap, 'verified': verified, 'controls': evidence}


def grade(module, answer, key, codes):
    readings = [key['steps'], *key['open']]
    grades = [module.fr.score_line(reading, answer, codes) for reading in readings]
    return {**{name: any(g[name] for g in grades) for name in ('core', 'kinds', 'all', 'count')},
            'wrong_ref': min(module.wrong_refs(g, answer, codes) for g in readings) > 0}


def probability_options(confidence, source):
    # (c311) b11963 can expose raw target logits for a verified draft token even when it omits the post-sampling list.
    return {**confidence.request_options(True), 'post_sampling_probs': {'post-sampling': True, 'target': False}[source]}


def examine(row, args, frozen, scales, model, seed, bench, folding, confidence):
    body = make_body(row, args, frozen, scales, model, seed)
    if confidence:
        body.update(probability_options(confidence, args.kind_prob_source))
    begin = time.monotonic()
    response = request(args.server, '/v1/chat/completions', body)
    wall_ms = round(1000 * (time.monotonic() - begin), 2)
    choice = response['choices'][0]
    msg = choice['message']
    content = msg.get('content') or ''
    fence = FENCE.fullmatch(content)
    candidate = fence.group(1) if fence and args.format == 'schema' else content
    main = args.arm.startswith('main-')
    field = 'actions' if main else 'steps'
    try:
        parsed = json.loads(candidate)
        valid = isinstance(parsed, dict) and isinstance(parsed.get(field), list) and (main or bool(parsed[field]))
    except ValueError:
        valid = False
    codes = row['codes']
    try:
        answer = bench.fr.parse(candidate)
        if not isinstance(answer, dict) or not isinstance(answer.get(field), list):
            answer = None
        elif main:
            answer = bench.adapt_today(answer['actions'], codes)
        folded = folding.fold(answer, codes)[0]
        scores = {name: {key: grade(bench, a, row[key], codes) for key in ('before', 'amended')}
                  for name, a in (('raw', answer), ('folded', folded))}
    except (KeyError, TypeError, ValueError, AttributeError):
        valid = False
        scores = {name: {key: grade(bench, None, row[key], codes) for key in ('before', 'amended')}
                  for name in ('raw', 'folded')}
    usage = response.get('usage') or {}
    timings = response.get('timings') or {}
    n_thought, source = thought_count(args.server, response, msg)
    result = {'id': row['id'], 'long': row['long'], 'model_read_seed': seed, 'scores': scores,
            'valid': valid, 'finish': choice.get('finish_reason'), 'marker_count': len(MARKER.findall(content)),
            'thought_marker_count': len(THOUGHT_MARKER.findall(content)),
            'fenced': bool(fence), 'reasoning_tokens': n_thought, 'reasoning_token_source': source,
            'reasoning_cap_exceeded': args.think_cap > 0 and n_thought > args.think_cap,
            'wall_ms': wall_ms, 'prompt_tokens': usage.get('prompt_tokens'),
            'output_tokens': usage.get('completion_tokens'),
            'cached_tokens': (usage.get('prompt_tokens_details') or {}).get('cached_tokens', timings.get('cache_n')),
            **{k: timings[k] for k in ('prompt_n', 'prompt_ms', 'predicted_n', 'predicted_ms',
                                       'prompt_per_second', 'predicted_per_second') if k in timings}}
    if confidence:
        if main:
            schema = frozen['main_schema']
            action_ref = schema['properties']['actions']['items']['$ref'].rsplit('/', 1)[-1]
            menu = schema['$defs'][action_ref]['properties']['kind']['enum']
        else:
            menu = bench.fr.KINDS
        result['kind_confidence'] = confidence.kind_read(response, menu)
    return result


def confidence_report(rows, tool):
    points = [r['kind_confidence'] for r in rows]
    decisions = [d for point in points for d in point['decisions']]
    first = next(({'id': r['id'], 'decision': d} for r in rows for d in r['kind_confidence']['decisions']
                  if d['status'] == 'measured'), None)
    grades = {}
    for key in ('before', 'amended'):
        grades[key] = tool.bin_counts([{'gap': r['kind_confidence']['gap'], 'kinds_right': r['scores']['raw'][key]['kinds'],
                                        'meaning_right': r['scores']['raw'][key]['core']} for r in rows])
    return {'lines': len(rows), 'line_status_counts': dict(Counter(p['status'] for p in points)),
            'decision_status_counts': dict(Counter(d['status'] for d in decisions)),
            'decision_reasons': dict(Counter(d['reason'] for d in decisions if 'reason' in d)),
            'lines_with_backend_alternatives': sum(p['tokens_with_alternatives'] > 0 for p in points),
            'first_measured_decision': first, 'raw_owner_grade_by_gap': grades}


def summarize(rows):
    def distribution(name):
        values = sorted(r[name] for r in rows if isinstance(r.get(name), (float, int)))
        return {k: values[math.ceil(len(values) * q) - 1] for k, q in (('p50', .5), ('p95', .95))} if values else {}
    return {'n': len(rows), 'valid': sum(r['valid'] for r in rows),
            'marker_lines': sum(r['marker_count'] > 0 for r in rows),
            'marker_count': sum(r['marker_count'] for r in rows),
            'lines_with_reasoning': sum(r['reasoning_tokens'] > 0 for r in rows),
            'reasoning_cap_exceeded': sum(r['reasoning_cap_exceeded'] for r in rows),
            'scores': {variant: {key: {stat: sum(r['scores'][variant][key][stat] for r in rows)
                                        for stat in ('core', 'kinds', 'all', 'count', 'wrong_ref')}
                                 for key in ('before', 'amended')} for variant in ('raw', 'folded')},
            'timing': {name: distribution(name) for name in
                       ('wall_ms', 'prompt_ms', 'predicted_ms', 'prompt_tokens', 'output_tokens',
                        'cached_tokens', 'prompt_per_second', 'predicted_per_second', 'reasoning_tokens')}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', required=True, help='Unique deployment name for this build, precision and template.')
    parser.add_argument('--arm', type=str.lower, choices=('t2-off', 't2-on', 'main-off', 'main-p'), required=True)
    parser.add_argument('--seeds', default='6501,6502')
    parser.add_argument('--assets', type=Path, default=Path('/opt/meravia-trials/inputs'))
    parser.add_argument('--results', type=Path, default=Path('/opt/meravia-trials/results'))
    parser.add_argument('--server', default='http://127.0.0.1:8080')
    parser.add_argument('--model', help='Defaults to the served model ID.')
    parser.add_argument('--slot', type=int, default=0)
    parser.add_argument('--t2-id', type=int)
    parser.add_argument('--p-id', type=int)
    parser.add_argument('--format', choices=('raw', 'schema'), default='raw')
    parser.add_argument('--think-cap', type=int, default=0)
    parser.add_argument('--long-only', action='store_true')
    parser.add_argument('--cap-probe-only', '--probe-only', action='store_true', help='Run the two synthetic raw-grammar checks and exit.')
    parser.add_argument('--kind-probs', action='store_true', help='Measure the top-five token probabilities at action-kind decisions.')
    parser.add_argument('--kind-prob-source', choices=('post-sampling', 'target'), default='post-sampling',
                        help='Use the post-sampling distribution or the raw target distribution before grammar and sampling.')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', args.tag):
        parser.error('Use a filename-safe run tag.')
    if args.think_cap < 0:
        parser.error('The thinking cap must be zero or a positive token count.')
    if args.think_cap and args.format != 'raw':
        parser.error('The capped-reader comparison requires its original raw grammar.')
    if args.cap_probe_only and not args.think_cap:
        parser.error('--cap-probe-only requires a positive --think-cap.')
    if args.kind_prob_source == 'target' and not args.kind_probs:
        parser.error('--kind-prob-source target requires --kind-probs.')
    seeds = [int(x) for x in args.seeds.split(',')]
    if len(set(seeds)) != len(seeds):
        parser.error('Use distinct model-read seeds.')
    root = args.assets / 'reader'
    manifest = json.loads((root / 'manifest.json').read_bytes())
    data = (root / 'frozen.json').read_bytes()
    if sha(data) != manifest['request_set_sha256']:
        raise SystemExit('Frozen request set checksum mismatch.')
    for name, pinned in manifest['sha256'].items():
        if name.startswith('reader/scorer/') and sha((args.assets / name).read_bytes()) != pinned:
            raise SystemExit('Scorer checksum mismatch for ' + name)
    frozen = json.loads(data)
    if frozen.get('version') != 2:
        raise SystemExit('This reader requires the joint main and T2 request archive.')
    all_rows = frozen['rows']
    if len(all_rows) != 63 or sum(r['long'] for r in all_rows) != 31 or len({r['id'] for r in all_rows}) != 63:
        raise SystemExit('Expected 63 frozen world IDs including 31 long IDs.')
    rows = [r for r in all_rows if r['long'] or not args.long_only]
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(root / 'scorer'))
    import bench2
    import fold
    confidence = None
    if args.kind_probs:
        import gemma_confidence as confidence

    scales, adapters = adapter_scales(args)
    model = args.model or request(args.server, '/v1/models')['data'][0]['id']
    properties = request(args.server, '/props')
    template = properties.get('chat_template') or ''
    family = 'main_' if args.arm.startswith('main-') else ''
    config = {'tag': args.tag, 'arm': args.arm, 'model': model, 'slot': args.slot, 'format': args.format,
              'think_cap': args.think_cap, 'long_only': args.long_only, 'n': len(rows), 'adapters': adapters,
              'lora': scales, 'request_set_sha256': manifest['request_set_sha256'], 'sampling': frozen[family + 'sampling'],
              'answer_tokens': frozen[family + 'answer_tokens'], 'cache_prompt': True, 'context': (properties.get('default_generation_settings') or {}).get('n_ctx'),
              'build_info': properties.get('build_info'), 'template_sha256': sha(str(template).encode()) if template else None,
              'model_file': Path(str(properties.get('model_path') or '')).name}
    if confidence:
        config['kind_probabilities'] = {'request': probability_options(confidence, args.kind_prob_source),
                                        'tool_sha256': sha(Path(confidence.__file__).read_bytes())}
        if args.kind_prob_source == 'target':
            config['kind_probabilities']['source'] = 'raw target distribution before grammar and samplers'
    args.results.mkdir(parents=True, exist_ok=True)
    proof = probe_thinking(args, model, scales, frozen) if args.think_cap else None
    if proof:
        file = args.results / f'{args.tag}__{args.arm}__cap-{args.think_cap}.probe.json'
        save(file, json.dumps({'config': config, 'cap_probe': proof}, indent=2))
        if args.cap_probe_only or not proof['verified']:
            print(json.dumps({'proof': str(file), 'verified': proof['verified'], 'scored_lines': 0,
                              'pre_json_reasoning_tokens': [r['reasoning_before_json_tokens'] for r in proof['controls']],
                              'finish': [r['finish'] for r in proof['controls']]}), flush=True)
            return
    for seed in seeds:
        tag = f'{args.tag}__{args.arm}__{seed}'
        prefix = args.results / tag
        meta = Path(str(prefix) + '.meta.json')
        out = Path(str(prefix) + '.rows.jsonl')
        summary = Path(str(prefix) + '.summary.json')
        run_config = dict(config, model_read_seed=seed)
        if meta.exists():
            if json.loads(meta.read_bytes())['config'] != run_config:
                raise SystemExit('Tag already used for a different configuration: ' + tag)
        else:
            if out.exists() or summary.exists():
                raise SystemExit('Found rows without their run metadata: ' + tag)
            save(meta, json.dumps({'config': run_config, 'synthetic_cap_probe': proof}, indent=2))
        completed = [json.loads(line) for line in out.read_text(encoding='utf-8').splitlines()] if out.exists() else []
        ids = {r['id'] for r in completed}
        if len(ids) != len(completed) or not ids <= {r['id'] for r in rows}:
            raise SystemExit('Result IDs disagree with the frozen set: ' + tag)
        for row in rows:
            if row['id'] in ids:
                continue
            try:
                result = examine(row, args, frozen, scales, model, seed, bench2, fold, confidence)
            except RuntimeError as error:
                if confidence:
                    failure = {'config': run_config, 'failed_id': row['id'], 'failure': str(error),
                               'completed_coverage': confidence_report(completed, confidence)}
                    save(Path(str(prefix) + '.failed-request.json'), json.dumps(failure, indent=2))
                raise
            completed.append(result)
            save(out, ''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in completed))
            if len(completed) % 10 == 0:
                print(f'{tag} {len(completed)}/{len(rows)}', flush=True)
        stats = {'config': run_config, 'synthetic_cap_probe': proof, 'evaluated': summarize(completed),
                 'long': summarize([r for r in completed if r['long']])}
        if confidence:
            stats['evaluated']['kind_probabilities'] = confidence_report(completed, confidence)
            stats['long']['kind_probabilities'] = confidence_report([r for r in completed if r['long']], confidence)
        save(summary, json.dumps(stats, indent=2))
        print(json.dumps({'run': tag, 'scored': len(completed), 'before_disputes_raw_core': stats['evaluated']['scores']['raw']['before']['core'],
                          'long_before_disputes_raw_core': stats['long']['scores']['raw']['before']['core'],
                          'summary': str(summary)}), flush=True)


if __name__ == '__main__':
    main()
