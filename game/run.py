"""Runs in GitHub Actions. Plays every open issue titled "look: X", oldest first.

Issue text is never executed or copied into anything. Only a single letter from the
title and the author's login are read, and both must match a strict pattern.
"""
import json, os, re, subprocess, sys
from pathlib import Path
from model import draw, new_state, play, TH

TITLE = re.compile(r'look: ([A-T])')
LOGIN = re.compile(r'[A-Za-z0-9-]{1,39}')


def gh(*args, data=None):
    r = subprocess.run(['gh', 'api', *args] + (['--input', '-'] if data else []),
                       input=json.dumps(data) if data else None, text=True, capture_output=True, check=True)
    return json.loads(r.stdout or 'null')


def save(st, out):
    out.mkdir(parents=True, exist_ok=True)
    (out / 'state.json').write_text(json.dumps(st, indent=1))
    for theme in TH:
        (out / f'board-{theme}.svg').write_text(draw(st, theme))


def main(out):
    f = out / 'state.json'
    st = json.loads(f.read_text()) if f.exists() else new_state()
    replies = []
    repo = os.environ.get('GITHUB_REPOSITORY')
    for i in (gh(f'repos/{repo}/issues?state=open&per_page=100&sort=created&direction=asc') if repo else []):
        m = TITLE.fullmatch(i['title'].strip())
        if 'pull_request' in i or not m or not LOGIN.fullmatch(i['user']['login']):
            continue
        if i['number'] in st.get('done', []):      # saved earlier, but the reply failed
            replies.append((i['number'], 'Your look is in.'))
            continue
        st, msg, _ = play(st, m[1], i['user']['login'])
        st['done'] = (st.get('done', []) + [i['number']])[-200:]
        replies.append((i['number'], msg))
    save(st, out)
    Path('replies.json').write_text(json.dumps(replies))


def reply():
    repo = os.environ['GITHUB_REPOSITORY']
    for n, msg in json.loads(Path('replies.json').read_text()):
        gh('-X', 'POST', f'repos/{repo}/issues/{n}/comments', data={'body': msg})
        gh('-X', 'PATCH', f'repos/{repo}/issues/{n}', data={'state': 'closed'})


if __name__ == '__main__':
    reply() if sys.argv[1] == 'reply' else main(Path(sys.argv[1]))
