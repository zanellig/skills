"""Run: python3 -I skills/productivity/session-audit/scripts/test_session_audit.py"""
import contextlib, io, json, os, re, subprocess, sys, tempfile, unittest
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_cites, digest, extract, stats


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, events):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(e, ensure_ascii=False) + '\n' for e in events)


def user(text, ts, origin=None, uuid=None, cwd='/work/app'):
    e = {'type': 'user', 'cwd': cwd, 'timestamp': ts, 'uuid': uuid or f'u-{ts}-{text[:20]}', 'message': {'role': 'user', 'content': text}}
    if origin:
        e['origin'] = {'kind': origin}
    return e


def reply(text, ts):
    return {'type': 'assistant', 'timestamp': ts, 'uuid': f'a-{ts}', 'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': text}]}}


def bash(cmd, ts):
    return {'type': 'assistant', 'timestamp': ts, 'message': {'role': 'assistant', 'model': 'claude-x',
            'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': cmd}}]}}


def rollout(path, sid, cwd, turns):
    events = [{'type': 'session_meta', 'timestamp': turns[0][2], 'payload': {'id': sid, 'cwd': cwd, 'source': 'cli', 'originator': 'codex_cli'}}]
    for turn_id, text, ts in turns:
        events += [{'type': 'event_msg', 'timestamp': ts, 'payload': {'type': 'task_started', 'turn_id': turn_id}},
                   {'type': 'response_item', 'timestamp': ts, 'payload': {'type': 'message', 'role': 'user', 'content': [{'type': 'input_text', 'text': text}]}}]
    write(path, events)


def icacls(path, *args):
    return subprocess.run(['icacls', '\\\\?\\' + os.path.abspath(path), *args], capture_output=True, check=True)


def share(path):
    """Let everyone read it: the access an audit must take away."""
    if os.name == 'nt':
        icacls(path, '/grant', '*S-1-1-0:(OI)(CI)RX' if os.path.isdir(path) else '*S-1-1-0:R')
    else:
        os.chmod(path, 0o755 if os.path.isdir(path) else 0o644)


def trustees(path):
    """Who its ACL names, by SID or SDDL alias, since account names are localised."""
    with tempfile.TemporaryDirectory() as tmp:
        icacls(path, '/save', f'{tmp}/acl')
        with open(f'{tmp}/acl', encoding='utf-16-le') as f:
            return set(re.findall(r';([^;()]+)\)', f.read()))


if os.name == 'nt':
    ME = re.search(r'S-1-[\d-]+', subprocess.run(['whoami', '/user'], capture_output=True, text=True, check=True).stdout).group()
    ME = 'LA' if ME.endswith('-500') else ME


class SessionAudit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, 'home')
        self.out = os.path.join(self.tmp.name, 'audit', 'out')
        proj = f'{self.home}/.claude/projects/-work-app'
        head = [user('Fix the login bug', '2026-10-20T10:00:00Z'), reply('Fixed.', '2026-10-20T10:01:00Z'),
                user('Now add tests', '2026-10-20T10:02:00Z')]
        write(f'{proj}/real.jsonl', head + [
            user('<task-notification>agent finished</task-notification>', '2026-10-20T10:03:00Z', origin='task-notification'),
            user('<github-event>coderabbit[bot] commented on the PR</github-event>', '2026-10-20T10:04:00Z'),
            user('Ship it', '2026-10-20T10:05:00Z')])
        # Resumed later: replays the first two turns (same event uuids), then adds work of its own.
        write(f'{proj}/resumed.jsonl', head + [user('Also update the docs', '2026-10-21T09:00:00Z'),
                                               bash('git commit -m docs', '2026-10-21T09:01:00Z')])
        # Forked with --fork-session: replayed events get new uuids and point at the originals.
        write(f'{proj}/forked.jsonl', [dict(e, uuid=f'new-{i}', forkedFrom={'sessionId': 'real', 'messageUuid': e['uuid']}) for i, e in enumerate(head)]
              + [user('Try another approach', '2026-10-21T11:00:00Z')])
        # Same opening words, no shared identity: separate sessions.
        write(f'{proj}/lookalike.jsonl', [dict(e, uuid=f'other-{i}') for i, e in enumerate(head)] + [user('Different work', '2026-10-21T12:00:00Z')])
        write(f'{self.home}/.claude/projects/-work-api/elsewhere.jsonl', [user('Fix the login bug', '2026-10-20T10:00:00Z', uuid=head[0]['uuid'], cwd='/work/api'),
                                                                         user('Now add tests', '2026-10-20T10:02:00Z', uuid=head[2]['uuid'], cwd='/work/api')])
        write(f'{proj}/commit.jsonl', [user('<command-message>commit</command-message>\n<command-name>/commit</command-name>\n<command-args></command-args>', '2026-10-22T13:00:00Z')])
        write(f'{proj}/ping.jsonl', [user('Reply only with Hi', '2026-10-22T10:00:00Z')])
        write(f'{proj}/greet.jsonl', [user('hola', '2026-10-22T11:00:00Z'), user('Hello Claude!', '2026-10-22T11:01:00Z')])
        write(f'{proj}/audit.jsonl', [user('# Session audit brief\n\nYou are auditing one chunk', '2026-10-22T12:00:00Z')])
        write(f'{proj}/real/subagents/agent-1.jsonl', [user('Explore the repo', '2026-10-20T10:01:00Z')])
        write(f'{proj}/sec.jsonl', [user('Review the settings page', '2026-10-23T10:00:00Z'), reply('Looking.', '2026-10-23T10:01:00Z'),
                                    user('Run a security review of the upload route', '2026-10-23T10:02:00Z')])
        # Codex history in a home whose name gives no hint; found by its content.
        write(f'{self.home}/.work-ai/sessions/2026/10/24/rollout-x.jsonl', [
            {'type': 'session_meta', 'timestamp': '2026-10-24T10:00:00Z', 'payload': {'id': 'cx1', 'cwd': '/work/app', 'source': 'cli', 'originator': 'codex_cli'}},
            {'type': 'event_msg', 'timestamp': '2026-10-24T10:00:01Z', 'payload': {'type': 'task_started', 'turn_id': 't1'}},
            {'type': 'response_item', 'timestamp': '2026-10-24T10:00:01Z', 'payload': {'type': 'message', 'role': 'user',
             'content': [{'type': 'input_text', 'text': '<environment_context>x</environment_context>'}, {'type': 'input_text', 'text': 'Plan the refactor'}]}}])
        rollout(f'{self.home}/.work-ai/sessions/2026/10/25/rollout-fork.jsonl', 'cx2', '/work/app',
                [('t1', 'Plan the refactor', '2026-10-24T10:00:01Z'), ('t2', 'Start with the parser', '2026-10-25T10:00:00Z')])
        rollout(f'{self.home}/.work-ai/sessions/2026/10/25/rollout-same-words.jsonl', 'cx3', '/work/app',
                [('t9', 'Plan the refactor', '2026-10-25T11:00:00Z'), ('t10', 'Start with the parser', '2026-10-25T11:01:00Z')])
        self.env = mock.patch.dict(os.environ, {'HOME': self.home, 'USERPROFILE': self.home, 'CODEX_HOME': '', 'CLAUDE_CONFIG_DIR': '',
                                                'XDG_CONFIG_HOME': '', 'XDG_DATA_HOME': ''})
        self.env.start()
        self.umask = os.umask(0o022)

    def tearDown(self):
        os.umask(self.umask)
        self.env.stop()
        self.tmp.cleanup()

    def extract(self, *args):
        self.printed = io.StringIO()
        with contextlib.redirect_stdout(self.printed):
            extract.main([self.out, *args])
        sessions = {os.path.basename(r['path']): r for r in map(json.loads, read(f'{self.out}/sessions.jsonl').splitlines())}
        turns = {os.path.basename(d['path']): d['turns'] for d in map(json.loads, read(f'{self.out}/turns.jsonl').splitlines())}
        return sessions, turns

    def test_exclusions(self):
        s, _ = self.extract()
        kinds = {k: v['kind'] for k, v in s.items()}
        self.assertEqual(kinds['ping.jsonl'], 'healthcheck')
        self.assertEqual(kinds['greet.jsonl'], 'greeting')
        self.assertEqual(kinds['audit.jsonl'], 'self')
        self.assertEqual(kinds['agent-1.jsonl'], 'subagent')
        self.assertEqual(kinds['sec.jsonl'], 'interactive')
        self.assertEqual(kinds['rollout-x.jsonl'], 'interactive')

    def test_health_check_prompts_can_be_replaced(self):
        s, _ = self.extract('--health-check', 'Are you up')
        self.assertEqual(s['ping.jsonl']['kind'], 'interactive')

    def test_accented_health_check_is_recognised(self):
        write(f'{self.home}/.claude/projects/-work-app/ping-es.jsonl', [user('Respondé únicamente DISPONIBLE', '2026-10-22T10:00:00Z')])
        s, _ = self.extract()
        self.assertEqual(s['ping-es.jsonl']['kind'], 'healthcheck')

    def test_windows_paths_and_shell_are_counted(self):
        base = r'C:\Users\dev\.agents\skills'
        e = bash('git push origin x', '2026-10-22T10:01:00Z')
        e['message']['content'][0]['name'] = 'PowerShell'
        e['message']['content'].append({'type': 'tool_use', 'name': 'Read', 'input': {'file_path': rf'{base}\commit\SKILL.md'}})
        write(f'{self.home}/.claude/projects/-work-app/win.jsonl', [
            user('Push the branch', '2026-10-22T10:00:00Z'), e,
            user(f'Base directory for this skill: {base}\\pr\n\nBody', '2026-10-22T10:02:00Z')])
        s, _ = self.extract()
        r = s['win.jsonl']
        self.assertEqual((r['cmd_tags'], r['skills_read'], r['skills_injected']), ({'push': 1}, ['commit'], ['pr']))

    def test_audit_dir_is_recognised_in_any_spelling_the_platform_accepts(self):
        nt = os.name == 'nt'
        named = os.path.join(self.home, '.agents', 'Audit', 'out')
        self.out = named.lower() if nt else named
        prompts = {'exact': named, 'tilde': '~/.agents/Audit/out', 'other-case': named.swapcase()}
        for name, path in prompts.items():
            write(f'{self.home}/.claude/projects/-work-app/{name}.jsonl', [user(f'Read {path}/sessions.jsonl', '2026-10-22T10:00:00Z')])
        s, _ = self.extract()
        self.assertEqual({n: s[f'{n}.jsonl']['kind'] for n in prompts},
                         {'exact': 'self', 'tilde': 'self', 'other-case': 'self' if nt else 'interactive'})

    def test_date_range(self):
        s, _ = self.extract('--since', '2026-10-22', '--until', '2026-10-23')
        self.assertEqual(sorted(s), ['audit.jsonl', 'commit.jsonl', 'greet.jsonl', 'ping.jsonl', 'sec.jsonl'])

    def test_date_range_keeps_sessions_resumed_into_it(self):
        s, _ = self.extract('--since', '2026-10-21', '--until', '2026-10-21')
        self.assertIn('resumed.jsonl', s)

    def test_codex_replies_reach_the_next_turn(self):
        path = f'{self.home}/.work-ai/sessions/2026/10/24/rollout-x.jsonl'
        with open(path, 'a', encoding='utf-8') as f:
            for e in ({'type': 'response_item', 'timestamp': '2026-10-24T10:00:02Z', 'payload': {'type': 'message', 'role': 'assistant',
                       'content': [{'type': 'output_text', 'text': 'Start with the parser.'}]}},
                      {'type': 'response_item', 'timestamp': '2026-10-24T10:00:03Z', 'payload': {'type': 'message', 'role': 'user',
                       'content': [{'type': 'input_text', 'text': 'No, the lexer first'}]}}):
                f.write(json.dumps(e) + '\n')
        _, t = self.extract()
        self.assertEqual(t['rollout-x.jsonl'][1]['prev_assistant'], 'Start with the parser.')

    def digest(self):
        self.dig = os.path.join(os.path.dirname(self.out), 'digests')
        with contextlib.redirect_stdout(io.StringIO()):
            digest.main([self.out, self.dig])

    def assert_private(self, top):
        """Nobody but the user (and SYSTEM and Administrators on Windows) is named on the dir or on any file in it."""
        paths = [top, *(os.path.join(top, f) for f in os.listdir(top))]
        self.assertGreater(len(paths), 1)
        for p in paths:
            if os.name == 'nt':
                self.assertEqual(trustees(p), {'SY', 'BA', ME}, p)
            else:
                self.assertEqual(os.stat(p).st_mode & 0o777, 0o700 if p == top else 0o600, p)

    def test_first_run_is_private(self):
        os.makedirs(self.out)
        for d in (os.path.dirname(self.out), self.out):  # inherited by both dirs, and granted on one of them directly
            share(d)
        self.extract()
        stats.main(self.out)
        self.digest()
        for d in (self.out, self.dig):
            self.assert_private(d)

    def test_second_run_drops_access_granted_on_the_old_files(self):
        os.makedirs(self.out)
        for f in ('sessions.jsonl', 'turns.jsonl', 'stats.json', 'session_index.json', 'turns.jsonl.new'):
            write(f'{self.out}/{f}', [])
            share(f'{self.out}/{f}')
        self.extract()
        self.assert_private(self.out)
        for f in ('stats.json', 'session_index.json'):
            share(f'{self.out}/{f}')
        os.umask(0o022)  # stats.py runs as its own process
        stats.main(self.out)
        self.digest()
        self.assert_private(self.out)
        self.assertNotIn('turns.jsonl.new', os.listdir(self.out))

    def test_failed_permission_change_keeps_the_old_audit_private(self):
        os.makedirs(os.path.dirname(self.out))
        share(os.path.dirname(self.out))
        self.extract()
        run, calls = subprocess.run, []

        def fail_at(n):
            def fake(args, **kw):
                calls.append(args)
                if len(calls) == n:
                    raise subprocess.CalledProcessError(1, args)
                return run(args, **kw)
            return fake

        for n in (1, 2, 3):
            calls.clear()
            with mock.patch('subprocess.run', fail_at(n)), contextlib.suppress(subprocess.CalledProcessError):
                self.extract()
            self.assert_private(self.out)

    def test_interrupted_write_keeps_the_old_audit_whole_and_private(self):
        self.extract()
        before = read(f'{self.out}/turns.jsonl')
        share(f'{self.out}/turns.jsonl')
        dumps, calls = json.dumps, []

        def interrupted(*args, **kw):
            calls.append(1)
            if len(calls) == 5:
                raise KeyboardInterrupt
            return dumps(*args, **kw)

        with mock.patch.object(extract.json, 'dumps', interrupted), self.assertRaises(KeyboardInterrupt):
            self.extract()
        self.assertEqual(len(calls), 5)
        self.assert_private(self.out)
        self.assertEqual(read(f'{self.out}/turns.jsonl'), before)
        self.assertEqual(sorted(os.listdir(self.out)), ['sessions.jsonl', 'turns.jsonl'])

    def killed_extract(self, module, name, call):
        """Run extract.py as its own process, which dies at the given call of module.name."""
        code = f"""
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, {os.path.dirname(os.path.abspath(__file__))!r})
import extract
real, calls = {module}.{name}, []
def dying(*args, **kw):
    calls.append(1)
    if len(calls) == {call}:
        os._exit(9)
    return real(*args, **kw)
{module}.{name} = dying
extract.main([{self.out!r}])
"""
        run = subprocess.run([sys.executable, '-I', '-c', code], capture_output=True, text=True)
        self.assertEqual(run.returncode, 9, run.stderr)

    def test_killed_run_leaves_a_whole_audit_or_one_the_next_steps_refuse(self):
        # The new turn keeps the same set of sessions, so a mix of old and new files would raise no error by itself.
        path = f'{self.home}/.claude/projects/-work-app/sec.jsonl'
        for case, where, whole in (('writing', ('json', 'dumps', 5), True), ('first swap', ('os', 'replace', 1), False),
                                   ('second swap', ('os', 'replace', 2), False)):
            with self.subTest(case):
                self.extract()
                before = [read(f'{self.out}/{f}') for f in ('sessions.jsonl', 'turns.jsonl')]
                with open(path, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(user(f'And another thing, {case}', '2026-10-23T11:00:00Z')) + '\n')
                self.killed_extract(*where)
                self.assert_private(self.out)
                dig = os.path.join(self.tmp.name, case, 'digests')
                for step in (lambda: stats.main(self.out), lambda: digest.main([self.out, dig])):
                    with contextlib.redirect_stdout(io.StringIO()):
                        if whole:
                            step()
                            self.assertEqual([read(f'{self.out}/{f}') for f in ('sessions.jsonl', 'turns.jsonl')], before)
                        else:
                            with self.assertRaisesRegex(SystemExit, 'incomplete.*extract.py again'):
                                step()
                            self.assertFalse(os.path.exists(dig))
                self.extract()
                with contextlib.redirect_stdout(io.StringIO()):
                    stats.main(self.out)
                    digest.main([self.out, os.path.join(self.tmp.name, case, 'after', 'digests')])
                self.assertEqual(sorted(os.listdir(self.out)), ['session_index.json', 'sessions.jsonl', 'stats.json', 'turns.jsonl'])

    def test_long_output_path(self):
        self.out = os.path.join(self.tmp.name, *(f'long path {i}' + '0123456789' * 5 for i in range(4)), 'Raw')
        self.assertGreater(len(self.out), 260)
        self.extract()
        stats.main(self.out)
        self.digest()
        for d in (self.out, self.dig):
            self.assert_private(d)

    def test_machine_turns_are_marked_not_counted(self):
        s, t = self.extract()
        self.assertEqual([u['machine'] for u in t['real.jsonl']][:5], [None, None, 'task-notification', 'ci-bot', None])
        self.assertEqual(s['real.jsonl']['n_machine'], 2)
        self.assertEqual(s['real.jsonl']['first_prompt'], 'Fix the login bug')

    def test_fork_keeps_only_its_unique_tail(self):
        s, t = self.extract()
        for f in ('resumed.jsonl', 'forked.jsonl'):
            self.assertEqual((s[f]['kind'], s[f]['merged_into']), ('fork', 'real'))
            self.assertNotIn(f, t)
        texts = [u['text'] for u in t['real.jsonl']]
        self.assertEqual(texts.count('Fix the login bug'), 1)
        self.assertEqual(texts[-2:], ['Also update the docs', 'Try another approach'])
        self.assertEqual(s['real.jsonl']['n_user'], 5)
        self.assertEqual((s['rollout-fork.jsonl']['kind'], s['rollout-fork.jsonl']['merged_into']), ('fork', 'cx1'))
        self.assertEqual(stats.main(self.out)['forks_merged'], 3)

    def test_fork_tail_counts_fold_into_the_kept_session(self):
        s, _ = self.extract()
        real = s['real.jsonl']
        self.assertEqual((real['cmd_tags'], real['tools'], real['models']), ({'commit': 1}, {'Bash': 1}, {'claude-x': 1}))
        self.assertEqual(real['last_ts'], '2026-10-21T11:00:00Z')

    def test_same_opening_words_without_shared_identity_stay_separate(self):
        s, _ = self.extract()
        for f in ('lookalike.jsonl', 'elsewhere.jsonl', 'rollout-same-words.jsonl'):
            self.assertEqual(s[f]['kind'], 'interactive', f)

    def test_command_only_session_is_kept(self):
        s, _ = self.extract()
        self.assertEqual((s['commit.jsonl']['kind'], s['commit.jsonl']['first_prompt']), ('interactive', '/commit'))

    def test_homes_are_found_by_content(self):
        alt = f'{self.home}/.config/claude-work/projects/-work-x'
        write(f'{alt}/alt.jsonl', [user('Port the CLI', '2026-10-26T10:00:00Z')])
        os.symlink(f'{self.home}/.work-ai', f'{self.home}/.work-ai-link')
        write(f'{self.home}/.nothing/projects/readme.txt', [])
        s, _ = self.extract('--since', '2026-10-24')
        self.assertEqual(sorted(s), ['alt.jsonl', 'rollout-fork.jsonl', 'rollout-same-words.jsonl', 'rollout-x.jsonl'])
        out, home = self.printed.getvalue(), extract.slashes(self.home)
        self.assertIn(f'claude {home}/.config/claude-work: 1 sessions, 2026-10-26 to 2026-10-26', out)
        self.assertIn(f'claude {home}/.claude: 0 sessions', out)
        self.assertIn(f'codex {home}/.work-ai: 3 sessions, 2026-10-24 to 2026-10-25', out)
        self.assertNotIn('.work-ai-link', out)
        self.assertNotIn('.nothing', out)

    def test_home_overrides(self):
        other = os.path.join(self.tmp.name, 'elsewhere')
        rollout(f'{other}/sessions/2026/10/26/rollout-o.jsonl', 'cx9', '/work/o', [('t1', 'Hello from elsewhere repo work', '2026-10-26T10:00:00Z')])
        s, _ = self.extract('--codex-home', other, '--claude-home', other)
        self.assertEqual(sorted(s), ['rollout-o.jsonl'])
        with mock.patch.dict(os.environ, {'CODEX_HOME': other}):
            s, _ = self.extract()
        self.assertIn('rollout-o.jsonl', s)
        self.assertIn('rollout-x.jsonl', s)

    def test_short_last_chunk_joins_the_one_before(self):
        for n in (2, 3):
            items = [(f'{i}' * 10,) for i in range(n - 1)] + [('z',)]
            got = digest.chunk(items, 10)
            self.assertEqual([t for c in got for t in c], items)
            self.assertEqual(len(got), n - 1)

    def test_security_sessions_go_only_to_gpt_chunks(self):
        self.extract()
        dig = os.path.join(self.tmp.name, 'audit', 'digests')
        with contextlib.redirect_stdout(io.StringIO()):
            digest.main([self.out, dig])
        status = json.loads(read(f'{dig}/status.json'))
        self.assertEqual(status, {'c01-claude': 'pending', 's01-gpt': 'pending'})
        self.assertIn('security review', read(f'{dig}/s01-gpt.md'))
        self.assertNotIn('security review', read(f'{dig}/c01-claude.md'))
        self.assertIn('M[ci-bot]', read(f'{dig}/c01-claude.md'))

    def test_citations(self):
        audit = os.path.join(self.tmp.name, 'audit')
        os.makedirs(f'{audit}/findings')
        self.extract()
        with contextlib.redirect_stdout(io.StringIO()):
            digest.main([self.out, f'{audit}/digests'])
        n = len(json.loads(read(f'{self.out}/session_index.json')))
        have = [int(l.split()[1][1:]) for l in read(f'{audit}/digests/c01-claude.md').splitlines() if l.startswith('### S')]
        good, bad = have[0], n + 50
        with open(f'{audit}/findings/c01-claude.md', 'w', encoding='utf-8') as f:
            f.write(f'Pattern one (S{good}).\nPattern two (S{bad}).\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check_cites.main([audit]), 1)
        self.assertIn(f'c01-claude.md:2: S{bad}', out.getvalue())
        self.assertIn('relaunch: s01-gpt', out.getvalue())
        self.assertEqual(json.loads(read(f'{audit}/digests/status.json'))['c01-claude'], 'done')
        with open(f'{audit}/findings/c01-claude.md', 'w', encoding='utf-8') as f:
            f.write(f'Pattern one (S{good}).\n')
        report = os.path.join(audit, 'report.html')
        with open(report, 'w', encoding='utf-8') as f:
            f.write(f'<p>S{good}</p><p>S{bad}</p>')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_cites.main([audit]), 0)
            self.assertEqual(check_cites.main([audit, '--report', report]), 1)

    def test_citation_ranges_check_every_id(self):
        audit = os.path.join(self.tmp.name, 'audit')
        os.makedirs(f'{audit}/digests')
        os.makedirs(f'{audit}/findings')
        with open(f'{audit}/digests/c01-claude.md', 'w', encoding='utf-8') as f:
            f.write('### S1 | x\n### S3 | y\n')
        with open(f'{audit}/findings/c01-claude.md', 'w', encoding='utf-8') as f:
            f.write('Pattern (S1–S3).\n')
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check_cites.main([audit]), 1)
        self.assertIn('c01-claude.md:1: S2', out.getvalue())

    def test_quoted_headings_are_not_session_ids(self):
        audit = os.path.join(self.tmp.name, 'audit')
        write(f'{self.home}/.claude/projects/-work-app/quote.jsonl', [user('Look at this digest:\n### S999 | fake', '2026-10-26T10:00:00Z')])
        self.extract()
        with contextlib.redirect_stdout(io.StringIO()):
            digest.main([self.out, f'{audit}/digests'])
        os.makedirs(f'{audit}/findings')
        name = next(n for n in json.loads(read(f'{audit}/digests/status.json')) if 'fake' in read(f'{audit}/digests/{n}.md'))
        with open(f'{audit}/findings/{name}.md', 'w', encoding='utf-8') as f:
            f.write('Pattern (S999).\n')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_cites.main([audit]), 1)

    def test_digests_refuse_to_overwrite_an_audit(self):
        self.extract()
        dig = os.path.join(self.tmp.name, 'audit', 'digests')
        with contextlib.redirect_stdout(io.StringIO()):
            digest.main([self.out, dig])
            with self.assertRaises(SystemExit):
                digest.main([self.out, dig])


if __name__ == '__main__':
    unittest.main()
