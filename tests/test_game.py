"""Plays NewtonRanger in the simulated Newton.

    python3 tests/test_game.py [-p] [-n games] [picture folder]

-p tests NewtonRanger.pkg instead of the source.  A simple robot captain plays
whole patrols at every level, and the rules are checked after each turn."""
import sys, time
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonRanger.pkg')
GAMES = 10
if '-n' in sys.argv: i = sys.argv.index('-n'); GAMES = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
PICS = sys.argv[1] if len(sys.argv) > 1 else None
LEVELS = ['Cadet', 'Pilot', 'Captain', 'Commodore', 'Legend']; LENGTHS = ['Short', 'Medium', 'Long']

def start(n, level=2, length=0):
    n.click('New'); n.pick(LEVELS[level]); n.run(200); n.pick(LENGTHS[length]); n.run(100); return G(n)
class G:
    """gS with plain attribute access"""
    def __init__(s, n): s.n = n
    def __getattr__(s, k): return s.n.v('gS')[sym(k)]
def text(n, key): return n.v('views')[sym(key)].get(sym('text'), '')
def page(n):
    v = n.v('gPageView'); return v.get(sym('text'), '') if v else ''
def fits(x):
    """lines when wrapped at a cautious 42 characters; the window holds 12"""
    import textwrap
    return sum(max(1, len(textwrap.wrap(l, 42))) for l in x.rstrip().replace('\r', '\n').split('\n'))
def ok(n):
    e = getattr(n.ip, 'errors', []); assert not e, e

def check(n):
    """what must always be true"""
    ok(n); s = G(n)
    if s.over: return
    m = s.map; cnt = lambda k: sum(1 for x in m if x == k)
    assert cnt(1) == 1 and m[(s.y - 1) * 9 + s.x - 1] == 1, 'the ship is not where it should be'
    assert len(s.here) == s.foes[s.sec] == cnt(2) + cnt(3) + cnt(4)
    for f in s.here:
        assert m[(f[sym('y')] - 1) * 9 + f[sym('x')] - 1] == f[sym('k')] and f[sym('hp')] > 0
    assert s.left == sum(s.foes) > 0, (s.left, sum(s.foes))
    assert all(s.foes[q] > 0 for q in s.lords)
    assert cnt(4) == sum(1 for q in s.lords if q == s.sec) or cnt(4) <= 1
    assert cnt(6) == s.fort[s.sec]
    assert 0 < s.energy <= 4000 and 0 <= s.shield <= 1500 and 0 <= s.torps <= 8, (s.energy, s.shield)
    assert s.day < s.endday and all(d >= 0 for d in s.dmg)
    for k in ('energyT', 'shieldT', 'info'): assert text(n, k)

def cheb(ax, ay, bx, by): return max(abs(ax - bx), abs(ay - by))
def go_beside(n, s, kind):
    """thrust until next to something of this kind"""
    at = None
    for _ in range(12):
        t = [(i % 9 + 1, i // 9 + 1) for i in range(81) if s.map[i] == kind]
        if not t or s.over: return False
        t = t[0]
        if cheb(s.x, s.y, *t) <= 1: return True
        c = [(i % 9 + 1, i // 9 + 1) for i in range(81) if s.map[i] == 0 and cheb(i % 9 + 1, i // 9 + 1, *t) == 1]
        if s.dmg[6]: c = [(s.x + a, s.y + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if 1 <= s.x + a <= 9 and 1 <= s.y + b <= 9 and s.map[(s.y + b - 1) * 9 + s.x + a - 1] == 0]
        if not c: return False
        c.sort(key=lambda p: (cheb(s.x, s.y, *p), n.rng.random())); q = c[0]
        if at == (s.x, s.y):                                    # blocked: go round
            q = n.rng.choice([(i % 9 + 1, i // 9 + 1) for i in range(81) if s.map[i] == 0 and (not s.dmg[6] or cheb(i % 9 + 1, i // 9 + 1, s.x, s.y) == 1)])
        at = (s.x, s.y); sec = s.sec; n.cell(*q); n.cell(*q); check(n)
        if s.sec != sec: return False
    return False

def robot(n, s, shots=None):
    """plays until the end; returns turns taken"""
    turns = 0
    while not s.over and turns < 900:
        turns += 1; r = n.rng.random(); n.run(40); check(n)
        dist = lambda k: ((k % 8 - s.sec % 8) ** 2 + (k // 8 - s.sec // 8) ** 2) ** .5
        if shots and turns == shots[0]: n.shot(shots[1])
        if r < .02:                                             # poke at everything now and then
            c = n.rng.choice(['Damage', 'More...', 'Speed 5', 'Dock', 'Drone', 'Best scores'])
            if c in n.buttons(): n.click(c)
            if n.popup: n.pick(n.rng.choice(n.popup[0]))
            if n.confirms: n.answer(n.rng.choice(['yes', 'no']))
            if 'Speed 5' not in n.buttons() and not s.dmg[5]:
                n.click(next(b for b in n.buttons() if b.startswith('Speed'))); n.pick('Speed 5')
            if s.dark: n.click('More...'); n.pick('End')
            continue
        if not s.shieldup and not s.dmg[4]: n.click('Shields'); n.pick('Raise'); continue
        if s.energy < 150 and not s.here: n.click('Rest'); n.pick('1 day'); continue
        low = s.energy < 1300 or (s.shield < 400 and s.energy < 2200)
        if s.here:
            f = min(s.here, key=lambda f: cheb(s.x, s.y, f[sym('x')], f[sym('y')]))
            if s.shield < 500 and s.energy > 1800: n.click('Shields'); n.pick('Fill'); check(n)
            if s.torps and not s.dmg[3] and s.energy > 200:
                n.cell(f[sym('x')], f[sym('y')])
                if n.v('gSel') is None: continue
                n.click('Torpedo')
                if n.popup: n.pick('Fire 1')
                continue
            if not s.dmg[2] and s.energy > 700:
                n.cell(f[sym('x')], f[sym('y')]); n.click('Beams')
                amt = [x for x in n.popup[0] if x.startswith('Just')]
                if amt and int(amt[0].split()[-1]) < s.energy - 200: n.pick('Just'); continue
                n.pick('400' if s.energy > 700 else '200'); continue
        elif s.fort[s.sec] and (low or s.torps < 3 or max(s.dmg) > 60) and not s.docked:
            if go_beside(n, s, 6): n.click('Dock'); check(n)
            continue
        elif max(s.dmg) > 60 and s.docked: n.click('Rest'); n.pick('Until'); continue
        forts = sorted((k for k in range(64) if s.fort[k]), key=dist)
        if (low or s.torps == 0) and forts and forts[0] != s.sec: goal = forts[0]
        else:
            known = sorted((k for k in range(64) if s.known[k] and k != s.sec), key=dist)
            unk = sorted((k for k in range(64) if s.known[k] is None and not s.dead[k]), key=dist)
            goal = known[0] if known else unk[0] if unk else n.rng.choice([k for k in range(64) if k != s.sec and not s.dead[k]])
            if s.siege and not s.dmg[7] and dist(s.siege[sym('sec')]) < 4 and s.siege[sym('sec')] != s.sec: goal = s.siege[sym('sec')]
        if s.dead[goal]: goal = n.rng.choice([k for k in range(64) if k != s.sec and not s.dead[k]])
        e = s.energy; at = s.sec; n.sector(goal)
        n.click('Jump')
        if s.sec == at and s.energy == e and not s.over:      # too far for now
            n.click('Rest'); n.pick('Half')
    return turns

def test_rules():
    n = Newton(seed=3)
    assert text(n, 'status') == 'Tap New to start a patrol'; n.click('Beams'); n.cell(3, 3)
    s = start(n); check(n)
    # two taps move, one only chooses
    s.map[:] = [0] * 81; s.map[40] = 1; s.here.clear(); s.foes[s.sec] = 0
    s.world[s.sec] = s.fort[s.sec] = 0; n.v('gS').update({sym('x'): 5, sym('y'): 5, sym('left'): sum(s.foes)})
    e = s.energy; n.cell(8, 5); assert (s.x, s.energy) == (5, e) and 'Tap again' in text(n, 'status'); n.cell(8, 5); assert (s.x, s.y) == (8, 5) and e - s.energy == 24 - 11
    s.map[(5 - 1) * 9 + 3] = 5; n.cell(1, 5); n.cell(1, 5); assert (s.x, s.y) == (5, 5), 'should stop before the sun'
    # a wounded raider dies to a "just enough" beam
    f = F(k=2, x=5, y=2, hp=300, full=300); s.here.append(f); s.map[9 + 4] = 2; s.foes[s.sec] = 1; n.v('gS')[sym('left')] += 1
    k = s.kraid; n.cell(5, 2); assert 'strength 300, range 3' in text(n, 'status'); n.click('Beams'); n.pick('Just'); assert s.kraid == k + 1; check(n)
    # shots show for a moment, then clear by themselves
    fx = lambda: len(n.v('gFx'))
    def foe():
        s.here.append(F(k=2, x=5, y=2, hp=300, full=300)); s.map[9 + 4] = 2; s.foes[s.sec] = 1; n.v('gS')[sym('left')] += 1
        n.cell(5, 2); n.click('Beams'); n.pick('Just'); assert fx() > 0
    n.run(2000); assert fx() == 0, 'shots stayed on the map'
    foe(); n.run(1000); foe(); n.run(1000); assert fx() > 0, 'an old timer cleared new shots'
    n.run(1000); assert fx() == 0
    foe(); q = next(k for k in range(64) if k != s.sec and s.foes[k] == 0 and s.known[k] is not None); n.sector(q); at = s.sec; n.click('Jump')
    assert s.sec != at and fx() == 0, 'shots followed us'; check(n); n.run(2000)
    s.map[:] = [0] * 81; s.map[4 * 9 + 4] = 1; s.here.clear(); n.v('gS')[sym('left')] -= s.foes[s.sec]; s.foes[s.sec] = 0
    s.world[s.sec] = 0; n.v('gS').update({sym('x'): 5, sym('y'): 5})
    # docking fills everything
    s.map[(5 - 1) * 9 + 5] = 6; s.fort[s.sec] = 1; n.v('gS').update({sym('torps'): 1, sym('energy'): 900}); n.click('Dock')
    assert s.docked and s.torps == 8 and s.energy == 4000; check(n)
    # shields and energy trade places
    n.click('Shields'); n.pick('Set to 50'); assert s.shield == 750 or s.energy == 4000; check(n)
    # the game comes back after closing
    p = n.prefs; day = s.day; n.close(n.base); ok(n)
    n = Newton(seed=4, prefs=p); s = G(n); assert s.day == day; check(n)
    # menus that need something first
    n.click('More...'); n.pick('Mine'); assert 'world' in text(n, 'status'), text(n, 'status')
    n.click('More...'); n.pick('Vent'); assert not n.confirms or n.answer('no'); ok(n)
    # prefs, help, about
    for m in ('ShowPrefs',): n.ip.send(n.base, m, [])
    n.click('OK', n.slips[-1]); ok(n)
    # help pages, and the longest possible damage report
    info = next(k for k in n.base[sym('kids')] if n.ip.lookup(k, sym('DoInfoHelp'), False)[1])
    n.ip.send(info, 'DoInfoHelp', []); sl = n.slips[-1]
    for i in range(3):
        assert fits(page(n)) <= 12, page(n)
        n.click('Next' if i < 2 else 'OK', sl)
    assert not n.slips
    n.ip.send(info, 'DoInfoAbout', []); assert '1.0.3' in page(n); n.click('OK', n.slips[-1])
    s.dmg[:] = [1234] * 9; n.click('Damage'); assert fits(page(n)) <= 12, page(n); n.click('OK', n.slips[-1])
    n.v('gS').update({sym('calls'): 2, sym('lostForts'): 1}); n.click('More...'); n.pick('Score'); assert fits(page(n)) <= 12
    n.close(n.base); assert not n.slips; ok(n)
    # both ways up
    for w, h in ((320, 434), (480, 274), (434, 320)):
        n = Newton(w, h, seed=6); start(n); n.run(100); L = n.ip.send(n.base, 'Layout', [])
        box = [L[k] for k in L if isinstance(L[k], Frame)] + list(L[sym('btns')])
        q = [[b[sym(k)] for k in ('left', 'top', 'right', 'bottom')] for b in box]
        for i, a in enumerate(q):
            assert a[0] >= 0 and a[2] <= w and a[3] <= h, a
            for b in q[:i]: assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (a, b)

if __name__ == '__main__':
    test_rules(); print('rules ok'); t = time.time()
    for lv in range(5):
        won = turns = 0; ends = {}; sc = []
        for g in range(GAMES):
            n = Newton(*((480, 274) if g % 2 else (320, 434)), seed=100 * lv + g)
            s = start(n, lv, g % 3); turns += robot(n, s, (12, '%s/l%d_%d.png' % (PICS, lv, g)) if PICS and g < 2 else None); ok(n)
            assert s.over, 'did not finish'; n.run(400); assert 'Score' in page(n), 'no final message'
            won += bool(s.won); ends[s.over] = ends.get(s.over, 0) + 1; sc.append(n.ip.send(n.base, 'Score', []))
            n.click('Best scores'); n.close(n.base); ok(n)
        print(LEVELS[lv], 'won', won, 'of', GAMES, 'turns', turns // GAMES, 'scores', sc, ends)
    print('%.0f s' % (time.time() - t))
