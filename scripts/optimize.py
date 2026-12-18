#!/usr/bin/env python3
"""Calibrate a fixed reviewer, then run a bounded search over text prompts."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import signal
import statistics
import sys
import time

HERE = Path(__file__).resolve().parent
DEFAULTS = dict(rounds=12, minutes=120, calls=300, patience=3, repeats=2,
                timeout=180, tolerance=1, min_gain=0.25, max_drop=1)
ROLES = {'generate', 'judge', 'revise'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(s):
    return type(s) is str and bool(s.strip())


def score(x):
    return x is None or (type(x) is int and 0 <= x <= 10)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def write(path, data):
    tmp = path.with_suffix(path.suffix + '.part')
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    tmp.write_text(data, encoding='utf-8')
    tmp.replace(path)


def learner_view(answer, first):
    obj = json.loads(answer)
    require(type(obj) is dict, 'Expected a JSON object for two-pass scoring')
    visible = {name: obj[name] for name in first['fields']}
    for name, value in visible.items():
        require(type(value) is str or (type(value) is list and all(map(text, value))),
                'Use plain text or lists of strings for the visible field ' + name)
    return visible


def validate(plan, demo=False):
    for k in ('rubric', 'prompt'):
        require(text(plan[k]), 'Missing ' + k)
    require(set(plan['models']) == ROLES, 'Specify all three model roles')
    for model in plan['models'].values():
        require(text(model) and not model.startswith('-') and
                (demo or model != 'REPLACE_ME'), 'Set each model identifier before a live run')
    criteria = plan['criteria']
    require(type(criteria) is list and criteria and all(map(text, criteria))
            and len(criteria) == len(set(criteria)), 'Use unique criterion names')
    blind = plan.get('first_pass')
    if blind is not None:
        require(type(blind['criteria']) is list and set(blind['criteria']) < set(criteria)
                and blind['criteria'] and len(set(blind['criteria'])) == len(blind['criteria'])
                and type(blind['fields']) is list and blind['fields'] and all(map(text,blind['fields']))
                and text(blind['rubric']), 'Set a strict subset of criteria and visible JSON fields')
    ids, groups, inputs = set(), {}, {}
    for split in ('calibration', 'development', 'holdout'):
        cases = plan[split]
        require(type(cases) is list and cases, 'Empty ' + split)
        for c in cases:
            require(text(c['id']) and c['id'] not in ids, 'Case IDs must be unique')
            ids.add(c['id'])
            require(text(c['group']) and text(c['input']) and type(c['evidence']) is str,
                    'Specify group, input and evidence for ' + c['id'])
            if blind:
                require(text(c['context']), 'Supply learner context, separate from the task input')
            for k, seen in [('group', groups), ('input', inputs)]:
                key = ' '.join(c[k].casefold().split())
                require(seen.setdefault(key, split) == split,
                        'Overlapping ' + k + ' across splits at ' + c['id'])
            if split == 'calibration':
                require(text(c['output']) and type(c['blocked']) is bool
                        and set(c['expected']) == set(criteria)
                        and all(map(score, c['expected'].values())), 'Invalid control ' + c['id'])
                if blind:
                    learner_view(c['output'], blind)
            else:
                for k in ('required','forbidden'):
                    require(type(c.get(k, [])) is list and all(map(text,c.get(k, []))),
                            'Literal checks must be lists of strings')
    require({c['blocked'] for c in plan['calibration']} == {True, False},
            'Include both a disqualifying error and an acceptable control')
    limits = {**DEFAULTS, **plan.get('limits', {})}
    require(set(limits) == set(DEFAULTS), 'Unrecognized limit')
    for key, value in limits.items():
        if key in ('min_gain', 'max_drop', 'tolerance'):
            require(type(value) in (int, float) and 0 <= value <= 10 and
                    (key != 'min_gain' or value > 0), 'Bad limit ' + key)
        else:
            require(type(value) is int and value > 0, 'Expected positive integer ' + key)
    plan['limits'] = limits
    return plan


def validate_reply(role, result, criteria):
    require(type(result) is dict, 'Expected a JSON object')
    if role == 'generate':
        require(text(result['output']), 'Missing generated output')
    elif role == 'revise':
        require(text(result['prompt']) and text(result['hypothesis']), 'Missing prompt or hypothesis')
    else:
        rows = result['ratings']
        require(type(rows) is list and len(rows) == len(criteria)
                and {r['criterion'] for r in rows} == set(criteria)
                and all(score(r['score']) and text(r['reason']) for r in rows),
                'Incomplete or invalid judge ratings')
        require(type(result['blockers']) is list and all(map(text,result['blockers'])),
                'Invalid blockers')
    return result


def fingerprint(plan, engine):
    files = [HERE / 'optimize.py', HERE / (engine + '.py')]
    return digest([plan, engine, [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]])


def judge_brief(plan):
    from model_calls import JUDGE_INSTRUCTIONS
    return dict(instructions=JUDGE_INSTRUCTIONS, criteria=plan['criteria'],
                rubric=plan['rubric'], first_pass=plan.get('first_pass'),
                judge_model=plan['models']['judge'], limits=plan['limits'])


def prepare(plan, folder, demo=False):
    plan = validate(plan, demo)
    engine = 'demo_model' if demo else 'model_calls'
    key = fingerprint(plan, engine)
    folder.mkdir(mode=0o700)
    (folder / 'calls').mkdir(mode=0o700)
    write(folder / 'plan.json', plan)
    write(folder / 'original.txt', plan['prompt'])
    if not demo:
        write(folder / 'judge.json', judge_brief(plan))
    write(folder / 'state.json', dict(engine=engine, key=key, phase='prepared',
          calls=0, seconds=0, best=0, history=[], approved=False, activity='Ready to calibrate'))
    return key[:12]


class Stop(Exception):
    """An expected pause or stopping rule."""


def numbers(report):
    return {r['criterion']:r['score'] for r in report['ratings']}


def summarize(records, criteria):
    means = {}
    for r in records:
        means.setdefault(r['id'], {key:[] for key in criteria})
        for k, v in numbers(r).items():
            means[r['id']][k].append(v)
    unknown = any(None in vals for d in means.values() for vals in d.values())
    avg = {i:{k:statistics.mean(v) if None not in v else None for k,v in d.items()}
           for i,d in means.items()}
    overall = None if unknown else statistics.mean(v for d in avg.values() for v in d.values())
    return dict(mean=overall, averages=avg, blocked=sorted({r['id'] for r in records if r['blockers']}),
                records=records)


def verdict(new, old, original, limits):
    """Do not let a series of marginal losses erase an original strength."""
    if new['mean'] is None or old['mean'] is None or original['mean'] is None:
        return False, 'Unverified rating'
    if new['blocked']:
        return False, 'Blocked on ' + ', '.join(new['blocked'])
    for i, ratings in new['averages'].items():
        for key, value in ratings.items():
            reference = max(old['averages'][i][key], original['averages'][i][key])
            if reference - value > limits['max_drop']:
                return False, f'{i} lost too much on {key}'
    if new['mean'] - old['mean'] + 1e-9 < limits['min_gain']:
        return False, 'Insufficient gain'
    return True, 'Cleared all checks and improved the mean'


@contextlib.contextmanager
def lock(folder):
    import fcntl
    with (folder / 'worker.lock').open('a') as f:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('Another worker is active in this directory') from None
        yield


class Search:
    def __init__(self, folder):
        self.root = folder
        self.state = read(folder / 'state.json')
        self.plan = read(folder / 'plan.json')
        engine = self.state['engine']
        require(engine in ('model_calls', 'demo_model'), 'Unknown engine')
        require(fingerprint(self.plan, engine) == self.state['key'],
                'Plan or code changed. Start a new run and recheck the judge.')
        if engine == 'demo_model':
            import demo_model as backend
        else:
            require(read(folder / 'judge.json') == judge_brief(self.plan),
                    'Displayed judge changed. Update the source plan and initialize a new trial.')
            import model_calls as backend
        self.invoke = backend.call
        self.limits = self.plan['limits']
        self.keys = self.plan['criteria']
        self.tick = time.monotonic()

    def checkpoint(self, **fields):
        now = time.monotonic()
        self.state['seconds'] += now - self.tick
        self.tick = now
        self.state.update(fields)
        write(self.root / 'state.json', self.state)

    def stop(self, phase, reason):
        self.checkpoint(phase=phase, activity=reason)
        raise Stop(reason)

    def ask(self, key, role, payload):
        # Reuse a completed call only when its entire input is identical on resume.
        path = self.root / 'calls' / (key + '.json')
        signature = digest([role, payload, self.state['key']])
        if path.exists():
            entry = read(path)
            require(entry['signature'] == signature, 'Unexpected cached input ' + key)
            return validate_reply(role, entry['reply'], payload.get('criteria',self.keys))
        self.checkpoint(activity=key)
        if (self.root / 'PAUSE').exists():
            self.stop('paused', 'Pause requested')
        left = self.limits['minutes']*60 - self.state['seconds']
        if left <= 0 or self.state['calls'] >= self.limits['calls']:
            self.stop('budget', 'Budget reached before completion. No verified winner.')
        self.checkpoint(calls=self.state['calls']+1, in_flight=min(self.limits['timeout'], left))
        result = self.invoke(role, payload, self.plan['models'][role], min(self.limits['timeout'], left))
        validate_reply(role, result, payload.get('criteria',self.keys))
        write(path, dict(signature=signature, role=role, request=payload, reply=result))
        self.checkpoint(in_flight=0)
        return result

    def judge(self, key, case, answer):
        first = self.plan.get('first_pass')
        if not first:
            return self.ask(key, 'judge', dict(input=case['input'], evidence=case['evidence'],
                            output=answer, rubric=self.plan['rubric'], criteria=self.keys))
        try:
            visible = learner_view(answer, first)
        except (ValueError, KeyError, TypeError):
            return dict(ratings=[dict(criterion=k, score=None,
                        reason='Missing or invalid learner-facing JSON') for k in self.keys],
                        blockers=['Invalid response format'])
        front = self.ask(key+'-front','judge',dict(input=case['context'],evidence='',
                    output=json.dumps(visible, ensure_ascii=False),
                    rubric=first['rubric'],criteria=first['criteria']))
        rest = [k for k in self.keys if k not in first['criteria']]
        back = self.ask(key+'-full','judge',dict(input=case['input'], evidence=case['evidence'],
                    output=answer, rubric=self.plan['rubric'], criteria=rest))
        return dict(ratings=front['ratings']+back['ratings'],
                    blockers=front['blockers']+back['blockers'])

    def controls(self, tag):
        rows = []
        for index,c in enumerate(self.plan['calibration']):
            result = self.judge(f'{tag}-control-{index}', c, c['output'])
            actual = numbers(result)
            errors = []
            for k,v in c['expected'].items():
                a = actual[k]
                if v is None or a is None:
                    if v != a:
                        errors.append(k)
                elif abs(a-v) > self.limits['tolerance']:
                    errors.append(k)
            if bool(result['blockers']) != c['blocked']:
                errors.append('blocker')
            rows.append(dict(id=c['id'], expected=c['expected'], expected_blocked=c['blocked'],
                             actual=result, failed=errors))
        write(self.root / (tag+'-controls.json'), rows)
        if tag == 'initial':
            gaps = [abs(numbers(r['actual'])[k] - v) for r in rows
                    for k,v in r['expected'].items()
                    if v is not None and numbers(r['actual'])[k] is not None]
            self.state['calibration'] = dict(
                cases=len(rows), failed=sum(bool(r['failed']) for r in rows),
                missed_blockers=sum(r['expected_blocked'] and not r['actual']['blockers'] for r in rows),
                false_alarms=sum(not r['expected_blocked'] and bool(r['actual']['blockers']) for r in rows),
                abstentions=sum(x['score'] is None for r in rows for x in r['actual']['ratings']),
                numeric_pairs=len(gaps), mean_absolute_gap=round(statistics.mean(gaps), 2) if gaps else None)
        if any(r['failed'] for r in rows):
            self.stop('review', 'Judge missed a control. Inspect ' + tag + '-controls.json and recalibrate.')

    def evaluate(self, tag, prompt, split):
        records = []
        for rep in range(self.limits['repeats']):
            for i,c in enumerate(self.plan[split]):
                key = f'{tag}-{rep}-{i}'
                output = self.ask(key+'-generate', 'generate', dict(prompt=prompt, input=c['input']))['output']
                reply = self.judge(key+'-judge', c, output)
                blockers = list(reply['blockers'])
                for term in c.get('required', []):
                    if term not in output:
                        blockers.append('Missing required text: ' + term)
                for term in c.get('forbidden', []):
                    if term in output:
                        blockers.append('Contains forbidden text: ' + term)
                records.append(dict(id=c['id'], repeat=rep+1, input=c['input'], output=output,
                                    ratings=reply['ratings'], blockers=blockers))
        report = summarize(records, self.keys)
        write(self.root / (tag+'.json'), dict(prompt=prompt,**report))
        return report

    def search(self):
        st, p, lim = self.state, self.plan, self.limits
        self.checkpoint(phase='running')
        original = self.evaluate('round-0', p['prompt'], 'development')
        if original['mean'] is None:
            self.stop('review','Baseline has an unverified rating. Check evidence before optimizing.')
        st['baseline'] = original['mean']
        best = read(self.root / ('round-%d.json' % st['best']))
        write(self.root / 'best.txt',best['prompt'])
        stalled = len(st['history']) - st['best']
        passes = 2 if p.get('first_pass') else 1
        batch = (1+passes) * lim['repeats']
        checks = passes * len(p['calibration'])
        holdout_calls = 2 * batch * len(p['holdout']) + checks
        per_round = 1 + batch * len(p['development']) + checks
        while 'stop_reason' not in st:
            n = len(st['history']) + 1
            if n > lim['rounds']:
                st['stop_reason'] = 'Round limit'
            elif stalled >= lim['patience']:
                st['stop_reason'] = 'No improvement for %d rounds' % stalled
            elif st.get('started') != n and st['calls'] + per_round + holdout_calls > lim['calls']:
                st['stop_reason'] = 'Reserved remaining call budget for final check'
            elif st.get('started') != n:
                # Estimate the time needed for one more round plus an unhurried final.
                per_call = st['seconds'] / max(1, st['calls'])
                estimate = 1.25 * per_call * (per_round + holdout_calls)
                if st['seconds'] + estimate > lim['minutes'] * 60:
                    st['stop_reason'] = 'Reserved estimated time for final check'
            if 'stop_reason' in st:
                break
            self.checkpoint(started=n)
            tag = f'round-{n}'
            self.controls(tag)
            previous = None
            if n > 1 and st['best'] != n-1:
                rejected = read(self.root / f'round-{n-1}.json')
                previous = dict(prompt=rejected['prompt'], feedback=rejected['records'],
                                decision=st['history'][-1]['reason'])
            proposal = self.ask(tag+'-revise', 'revise',
                dict(prompt=best['prompt'], round=n, feedback=best['records'], last_rejection=previous))
            candidate = self.evaluate(tag, proposal['prompt'], 'development')
            ok, reason = verdict(candidate, best, original, lim)
            prompt_hash = digest(proposal['prompt'].strip())
            if (prompt_hash == digest(p['prompt'].strip())
                    or any(h['prompt_hash'] == prompt_hash for h in st['history'])):
                ok, reason = False, 'Already tested this prompt'
            st['history'].append(dict(round=n, prompt_hash=prompt_hash, score=candidate['mean'], accepted=ok, reason=reason,
                                       hypothesis=proposal['hypothesis']))
            if ok:
                best = dict(prompt=proposal['prompt'], **candidate)
                st['best'] = n
                stalled = 0
                write(self.root / 'best.txt',best['prompt'])
            else:
                stalled += 1
            self.checkpoint(activity=f'Round {n}: {reason}')
            print(f'Round {n}: {reason}', flush=True)
        self.checkpoint()
        if not st['best']:
            self.stop('complete','No challenger cleared the checks. Keep the original for review.')
        # All optimization has stopped. No final data can reach another revision.
        self.controls('final')
        old = self.evaluate('final-original', p['prompt'], 'holdout')
        new = self.evaluate('final-candidate', best['prompt'], 'holdout')
        passed, reason = verdict(new, old, old, lim)
        self.checkpoint(phase='complete', activity='Final comparison finished',
                        final=dict(original=old['mean'], candidate=new['mean'],
                                   recommend=passed, reason=reason))

    def work(self, action, token=''):
        st = self.state
        if action == 'calibrate':
            require(st['phase']=='prepared', 'Calibration already started')
        elif action == 'run':
            require(st['phase']=='ready' and token==st['key'][:12],
                    'Review initial-controls.json and supply --trust with the matching ID')
            self.checkpoint(approved=True,phase='running')
        elif action == 'resume':
            # A held worker lock excludes live sessions. Charge interrupted calls conservatively.
            require(st['phase'] in ('paused','calibrating','running'), 'Only interrupted runs can resume')
            if st['phase'] != 'paused' and st.get('in_flight'):
                st['seconds'] += st['in_flight']
            self.checkpoint(in_flight=0)
            (self.root / 'PAUSE').unlink(missing_ok=True)
        else:
            raise ValueError('Unknown action')
        try:
            if not st['approved']:
                self.checkpoint(phase='calibrating')
                self.controls('initial')
                self.checkpoint(phase='ready',activity='Review initial-controls.json before trusting this judge')
            else:
                self.search()
        except Stop:
            pass
        except (Exception, KeyboardInterrupt) as exc:
            self.checkpoint(phase='paused',activity=f'{type(exc).__name__}: {str(exc)[:400]}')
            raise


def status(folder):
    st = read(folder / 'state.json')
    print(json.dumps(dict(engine=st['engine'], id=st['key'][:12], phase=st['phase'],
        activity=st['activity'], calls=st['calls'], active_seconds=round(st['seconds'],1),
        rounds=len(st['history']), best=st['best'], stop=st.get('stop_reason'),
        calibration=st.get('calibration'), final=st.get('final')),indent=2))
    return st


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True,dest='action')
    for action in ['init','calibrate','run','pause','resume','status','demo']:
        cmd = sub.add_parser(action)
        if action=='init':
            cmd.add_argument('plan', type=Path)
        cmd.add_argument('folder',type=Path)
        if action=='run':
            cmd.add_argument('--trust',required=True,help='ID of the calibrated plan')
    args=parser.parse_args()
    action,folder=args.action,args.folder
    if action=='demo':
        print('SCRIPTED DEMO. No AI models or external services.')
        plan = read(HERE.parent / 'examples/plan.json')
        key = prepare(plan,folder,True)
        with lock(folder):
            Search(folder).work('calibrate')
            Search(folder).work('run',key)
    elif action=='init':
        prepare(read(args.plan),folder)
    elif action=='pause':
        require((folder/'state.json').is_file(),'No run here')
        (folder/'PAUSE').touch()
    elif action!='status':
        with lock(folder):
            Search(folder).work(action,getattr(args,'trust',''))
    st=status(folder)
    return 2 if st['phase'] in ('budget','review') else 0


def interrupt(signum, frame):
    raise KeyboardInterrupt(f'Interrupted by signal {signum}')


if __name__=='__main__':
    os.umask(0o077)
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, interrupt)
    try:
        sys.exit(main())
    except (KeyError, ValueError, TypeError, RuntimeError, OSError) as error:
        sys.exit(str(error))
