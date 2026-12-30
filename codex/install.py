#!/usr/bin/env python3
"""Bootstrap this dev kit in a fresh cloud-agent home (Python 3.11+)."""

import argparse
import json
import os
from pathlib import Path
import re
import sys
import tomllib

import skill_entries

DIRECTORY = Path(__file__).resolve().parent


def merge_context_config(content, config):
    settings = tomllib.loads((DIRECTORY / 'context.toml').read_text(encoding='utf-8'))
    additions = []
    for key, value in settings.items():
        if key not in config:
            additions.append(f'{key} = {value:_}\n')
            continue
        if type(config[key]) is int and config[key] == value:
            continue
        assignment = (
            rf'''(?m)^[ \t]*(?:{key}|'{key}'|"[^"\r\n]*")[ \t]*='''
            r'[ \t]*(?P<value>[+-]?[0-9][0-9A-Fa-f_xob]*)(?=[ \t]*(?:#|\r?$))'
        )
        for match in re.finditer(assignment, content):
            start, end = match.span('value')
            candidate = content[:start] + f'{value:_}' + content[end:]
            # A similar line in a table or multiline string leaves the root value unchanged.
            if tomllib.loads(candidate).get(key) == value:
                content = candidate
                break
        else:
            raise ValueError(f'config.toml: expected an integer assignment for {key}')
    return ''.join(additions) + content


def installation(home):
    """Build the first-install files and links; leave existing installations to an Agent."""
    codex = home / '.codex'
    configured_home = os.environ.get('CODEX_HOME')
    if configured_home and Path(configured_home).expanduser().resolve() != codex:
        raise ValueError('CODEX_HOME must match --home/.codex')
    override = codex / 'AGENTS.override.md'
    if override.exists() and override.read_text().strip():
        raise ValueError(f'{override} overrides kit instructions; resolve it before initialization')

    links = {
        codex / 'AGENTS.md': DIRECTORY / 'AGENTS.md',
        codex / 'hooks/session-start.py': DIRECTORY / 'hooks/session-start.py',
    }
    # These aliases are created below after preflight rejects occupied targets.
    skills = skill_entries.entries(home, bootstrap=True)
    gaps = skill_entries.source_gaps()
    if gaps:
        raise ValueError('; '.join(gaps))
    for entry in skills:
        links[Path(entry['target'])] = Path(entry['source'])

    hooks = (DIRECTORY / 'hooks.json').read_bytes()
    json.loads(hooks)
    files = {codex / 'hooks.json': hooks}

    config_path = codex / 'config.toml'
    original_config = config_path.read_bytes() if config_path.exists() else b''
    content = original_config.decode('utf-8')
    config = tomllib.loads(content)
    if 'agents' in config or 'config' in config.get('skills', {}):
        raise ValueError(f'{config_path}: agents or skills.config already configured; use an Agent to integrate the kit')
    lines = [merge_context_config(content, config), '', '[agents]', 'max_concurrent_threads_per_session = 20']
    for entry in skills:
        for setting in entry['config']:
            lines.extend(['', '[[skills.config]]',
                          'path = ' + json.dumps(setting['path'], ensure_ascii=False), 'enabled = false'])
    candidate = '\n'.join(lines) + '\n'
    tomllib.loads(candidate)
    files[config_path] = candidate.encode('utf-8')

    # Preflight all owned destinations before creating the first entry.
    for target in [*links, *files]:
        for parent in target.parents:
            if parent == home:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f'installation parent must be an ordinary directory: {parent}')
        if target == config_path and target.is_file() and not target.is_symlink():
            continue
        if target.exists() or target.is_symlink():
            raise ValueError(f'{target} already exists; use an Agent for updates or reconciliation')
    for source in links.values():
        if not source.exists():
            raise ValueError(f'missing installation source: {source}')
    return links, files, original_config


def install(home):
    links, files, original_config = installation(home)
    config_path = home / '.codex/config.toml'
    # known-limit: bootstrap is single-process and nontransactional. Discard a failed
    # cloud home and initialize a fresh one; existing environments use the Agent installer.
    for target, source in links.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(source)
    for target, content in files.items():
        target.parent.mkdir(parents=True, exist_ok=True)
        if target == config_path and target.exists():
            # Bootstrap runs in one initialization process, before the Agent starts.
            if target.read_bytes() != original_config:
                raise ValueError(f'{target} changed during initialization')
            target.write_bytes(content)
        else:
            with target.open('xb') as output:
                output.write(content)
            target.chmod(0o600)
    errors = skill_entries.check(home)['missing']
    if errors:
        raise ValueError('; '.join(errors))
    return {'status': 'disk_ready', 'links': len(links), 'files': len(files),
            'runtime_verified': False,
            'next_step': 'Run Codex doctor; review new hooks in /hooks where supported, then start the Agent'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home(), help='target user home; defaults to current user')
    args = parser.parse_args(argv)
    try:
        print(json.dumps(install(args.home.expanduser().resolve()), ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({'status': 'failed', 'error': str(error)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
