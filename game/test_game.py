import json, sys
from pathlib import Path
import xml.dom.minidom as x
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import model as m, run


def test_a_look_removes_doubt_and_score_matches():
    st = m.new_state(); d = m.doubt(st['looks'])
    st, msg, ok = m.play(st, 'K', 'ann')
    assert ok and abs((d - m.doubt(st['looks'])) - st['last']['gain']) < .06


def test_players_have_a_limit():
    st = m.new_state()
    for s in 'DDDDD': st, _, ok = m.play(st, s, 'ann'); assert ok
    n = len(st['looks']); st, msg, ok = m.play(st, 'K', 'ann')
    assert not ok and len(st['looks']) == n


def test_greedy_play_finishes_a_round():
    st = m.new_state()
    for i in range(30):
        g = m.gains(st['looks']); st, _, _ = m.play(st, max(g, key=g.get), f'p{i}')
        if st['round'] == 2: break
    assert st['round'] == 2 and 8 <= i <= 18, i


def test_picture_is_valid_and_escaped():
    st = m.new_state(); st, _, _ = m.play(st, 'K', 'ann'); st['last']['by'] = '<script>'
    for t in m.TH: assert '<script>' not in m.draw(st, t); x.parseString(m.draw(st, t))


@pytest.mark.parametrize('title', ['look: Z', 'look: K; rm -rf /', 'look: K$(id)', 'look:', 'look: KK', 'hello'])
def test_bad_titles_are_ignored(title):
    assert not run.TITLE.fullmatch(title)


def test_full_run_with_fake_github(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path); monkeypatch.setenv('GITHUB_REPOSITORY', 'a/b'); calls = []
    issues = [dict(number=1, title='look: K', user=dict(login='ann')), dict(number=2, title='bug', user=dict(login='bo')),
              dict(number=3, title='look: A', user=dict(login='bo'))]
    monkeypatch.setattr(run, 'gh', lambda *a, data=None: calls.append((a, data)) or issues)
    run.main(tmp_path / 'live'); run.reply()
    st = json.loads((tmp_path / 'live/state.json').read_text())
    assert st['total'] == 2 and st['done'] == [1, 3]
    assert [c[1] for c in calls if c[1] and 'state' in c[1]] == [{'state': 'closed'}] * 2
    run.main(tmp_path / 'live')      # same issues again must not count twice
    assert json.loads((tmp_path / 'live/state.json').read_text())['total'] == 2
