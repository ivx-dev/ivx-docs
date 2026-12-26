#!/usr/bin/env python3
"""Walk every state the model can reach and check the laws; then the tables' rows."""
import sys
from collections import deque
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from layout_model import *

def explore(cast, limit=400000):
    evs = [e for e in events() if e[0] not in ("open", "raise", "close") or e[1] in cast]
    seen = {canon(init()): init()}
    q = deque([init()]); edges = 0; bad = []
    def fail(law, s, ev, extra=""):
        if len(bad) < 12: bad.append((law, canon(s), ev, extra))
    while q:
        s = q.popleft(); f = phi(s)
        # L1 the widths fill the screen and nothing overlaps
        if sum(f["rect"]) != SCREEN or min(f["rect"]) < 0: fail("L1", s, None)
        # L7 a first-priority holder is never under its container, but for the person's own not-now
        h = f["holder"]
        if h and CAST[h]["prio"] == 2 and f["left"] < 1 and s["notnow"] != h: fail("L7", s, None)
        if any(CAST[p]["prio"] == 2 for p in s["views"]) and (h is None or CAST[h]["prio"] != 2): fail("L7a", s, None)
        # L12 a forbidden picture is nowhere
        for p in s["views"]:
            if not allowed(s, p) and (h == p or f["top"] == p): fail("L12", s, None)
        for ev in evs:
            n = step(s, ev)
            if n is None: continue
            edges += 1; g = phi(n)
            # L4 only a person's event changes a wish (wanted sizes, Nina's wish, what is open)
            if ev[0] in ("quiet", "urgent", "call", "car"):
                if (n["wn"], n["yielded"], n["home_a"], n["views"]) != (s["wn"], s["yielded"], s["home_a"], s["views"]):
                    fail("L4", s, ev)
            # L5 a cause of the world that begins and ends leaves nothing behind
            if ev[0] in ("call", "car"):
                back = step(n, (ev[0], not ev[1]))
                if back is None or canon(back) != canon(s): fail("L5", s, ev)
            # L6 an opening takes the seat only from a lower priority; nothing else changes its holder
            if ev[0] in ("open", "raise"):
                q_ = ev[1]
                if g["holder"] != h:
                    if g["holder"] != q_: fail("L6a", s, ev, str((h, g["holder"])))
                    elif h is not None and h in n["views"] and h in claimants(n) and not CAST[q_]["prio"] > CAST[h]["prio"]:
                        fail("L6b", s, ev)
                    # L8 what gave way is on top of the middle, not lost
                    if h is not None and h in n["views"] and h in claimants(n) and g["top"] != h: fail("L8", s, ev)
            # L11 nothing is ended by the layout: only close removes a view
            if ev[0] != "close" and set(n["views"]) < set(s["views"]): fail("L11", s, ev)
            # L9 a step and its opposite return (what is shown)
            if ev[0] == "left" and ev[1] > 0:
                b = step(n, ("left", -1))
                if b is None or (phi(b)["rect"], phi(b)["holder"]) != (f["rect"], f["holder"]): fail("L9", s, ev, str(b and phi(b)))
            if ev[0] == "nina":
                b = step(n, ("nina", 1 - ev[1]))
                if b is None or phi(b)["rect"] != f["rect"]: fail("L9n", s, ev)
            # L10 opened and closed at once, with the attention gone again: as if it had never been
            if ev[0] == "open" and ev[1] not in s["views"]:
                a_ = phi(run([("close", ev[1]), ("quiet", None)], n)); b_ = phi(run([("quiet", None)], s))
                wish = lambda z: ([p for p, v in sorted(z["views"].items(), key=lambda x: x[1][0]) if CAST[p]["reach"] == "left"], sorted((p, v[2]) for p, v in z["views"].items()), z["wn"], sorted(z["yielded"]))
                z = run([("close", ev[1]), ("quiet", None)], n)
                if a_["holder"] != b_["holder"] or a_["top"] not in (b_["top"], "home") or wish(z) != wish(s): fail("L10", s, ev, f"{a_} {b_}")
            # L2 two events of the world, in either order, give the same
            if ev[0] in ("call", "car", "quiet", "urgent"):
                for e2 in (("call", not s["call"]), ("car", not s["parked"]), ("quiet", None)):
                    if e2[0] == ev[0]: continue
                    x = step(n, e2); y0 = step(s, e2); y = step(y0, ev) if y0 is not None else None
                    if x is not None and y is not None and canon(x) != canon(y): fail("L2", s, (ev, e2))
            k = canon(n)
            if k not in seen:
                seen[k] = n; q.append(n)
                if len(seen) > limit: return len(seen), edges, bad, False
    return len(seen), edges, bad, True

def show(seq):
    f = phi(run(seq)); return f["holder"], f["top"], f["rect"]

ROWS = [  # (what, events, holder, top, rectangles)
 ("20.11c full, left free",            [("open","climate")],                               None,   "climate", (0,910,370)),
 ("20.11c full, navigation on left",   [("open","nav"),("open","climate")],                "nav",  "climate", (455,455,370)),
 ("20.11c full, a film on left",       [("open","film"),("open","climate")],               "film", "climate", (455,455,370)),
 ("20.11c full, the radio on left",    [("open","radio"),("open","climate")],              "radio","climate", (0,910,370)),
 ("   ... and Climate closed",         [("open","radio"),("open","climate"),("close","climate")], "radio","home", (455,455,370)),
 ("20.11c left, left free",            [("open","film")],                                  "film", "home",    (455,455,370)),
 ("20.11c left(film), navigation",     [("open","nav"),("open","film")],                   "nav",  "film",    (455,455,370)),
 ("20.11c navigation, a film on left", [("open","film"),("open","nav")],                   "nav",  "film",    (455,455,370)),
 ("20.11c navigation, radio on left",  [("open","radio"),("open","nav")],                  "nav",  "radio",   (455,455,370)),
 ("20.11c film, the radio on left",    [("open","radio"),("open","film")],                 "radio","film",    (455,455,370)),
 ("20.11c film moves, a card is open", [("open","film"),("open","climate"),("open","nav")],"nav",  "film",    (455,455,370)),
 ("20.11c a second that returns",      [("open","nav"),("open","auto")],                   "nav",  "auto",    (455,455,370)),
 ("20.11d owner: nav, then the radio", [("open","nav"),("open","radio")],                  "nav",  "radio",   (455,455,370)),
 ("20.11d nav full, then the radio",   [("open","nav"),("left",1),("open","radio")],       "nav",  "radio",   (455,455,370)),
 ("   ... and the attention gone",     [("open","nav"),("left",1),("open","radio"),("quiet",None)], "nav","radio",(910,0,370)),
 ("20.11d a film, then the radio",     [("open","film"),("open","radio")],                 "film", "radio",   (455,455,370)),
 ("20.11d Nina small, nav + radio",    [("nina",0),("open","nav"),("open","radio")],       "nav",  "radio",   (640,640,0)),
 ("owner: radio, then a route",        [("open","radio"),("open","nav")],                  "nav",  "radio",   (455,455,370)),
 ("   ... and the route ended",        [("open","radio"),("open","nav"),("close","nav")],  "radio","home",    (455,455,370)),
 ("20.11a film, the car moves",        [("open","film"),("car",False)],                    None,   "home",    (0,910,370)),
 ("   ... and parked again",           [("open","film"),("car",False),("car",True)],       "film", "home",    (455,455,370)),
 ("20.11a nav full, a call",           [("open","nav"),("left",1),("quiet",None),("call",True)], "nav","home", (455,455,370)),
 ("20.11b left at 2 pushes Nina",      [("open","film"),("left",1),("left",1)],            "film", "home",    (1280,0,0)),
 ("20.11d the corner on navigation",   [("open","nav"),("corner",None)],                   "nav",  "home",    (0,910,370)),
 ("   ... and back after T",           [("open","nav"),("corner",None),("quiet",None)],    "nav",  "home",    (455,455,370)),
 ("new: Climate first, then the radio",[("open","climate"),("open","radio")],              "radio","climate", (455,455,370)),
 ("new: film, car moves, radio, parked", [("open","film"),("car",False),("open","radio"),("quiet",None),("car",True)], "radio","home",(455,455,370)),
 ("   ... Home pressed before the drive", [("open","film"),("home",None),("car",False),("open","radio"),("quiet",None),("car",True)], "radio","home",(455,455,370)),
 ("new: film+radio waiting, drive, park", [("open","film"),("open","radio"),("home",None),("car",False),("car",True)], "film","home",(455,455,370)),
 ("new: nav at 2 swiped smaller stays",  [("open","nav"),("left",1),("left",-1),("quiet",None)], "nav","home",(455,455,370)),
 ("new: Home pressed over Climate",      [("open","radio"),("open","climate"),("home",None)], "radio","home",(455,455,370)),
 ("new: nav ends, the film waiting",     [("open","nav"),("open","film"),("close","nav")], "film","home",(455,455,370)),
 ("new: radio, route, Climate, route ends", [("open","radio"),("open","nav"),("open","climate"),("close","nav")], "radio","climate",(0,910,370)),
 ("product 1: a card closed leaves Home",   [("open","climate"),("open","weather"),("close","weather")], None,"home",(0,910,370)),
 ("product 2: Home touched, left large",   [("open","film"),("left",1),("home",None)], "film","home",(455,455,370)),
 ("   ... and ten seconds later",          [("open","film"),("left",1),("home",None),("quiet",None)], "film","home",(910,0,370)),
 ("product 3: the folded radio's tab",     [("open","radio"),("open","climate"),("raise","radio")], "radio","climate",(455,455,370)),
 ("   ... and Climate turned to again",    [("open","radio"),("open","climate"),("raise","radio"),("raise","climate")], "radio","climate",(0,910,370)),
 ("product 4: a film asked while moving",  [("car",False),("open","film")], None,"home",(0,910,370)),
 ("product 4: a film in the middle, drive",[("open","nav"),("open","film"),("car",False)], "nav","home",(455,455,370)),
 ("product 4: a film on the left, drive",  [("open","film"),("quiet",None),("car",False)], None,"home",(0,910,370)),
 ("   ... and parked again",               [("open","film"),("quiet",None),("car",False),("car",True)], "film","home",(455,455,370)),
 ("product 1: closing ends the attention", [("open","nav"),("left",1),("open","weather"),("close","weather")], "nav","home",(910,0,370)),
 ("product 5: Nina small, a whole-screen wish", [("open","film"),("left",1),("left",1),("open","weather"),("nina",0),("close","weather")], "film","home",(1280,0,0)),
 ("   ... and parked again",               [("open","nav"),("open","film"),("car",False),("car",True)], "nav","film",(455,455,370)),
 ("product 5: Nina's sign while pushed",   [("open","film"),("left",1),("left",1),("nina",1)], "film","home",(910,0,370)),
 ("product 7: nav not now, a film asked",  [("open","nav"),("corner",None),("open","film")], "nav","film",(0,910,370)),
 ("   ... and ten seconds later",          [("open","nav"),("corner",None),("open","film"),("quiet",None)], "nav","film",(455,455,370)),
 ("new: film folded away, radio, tab", [("open","film"),("corner",None),("open","radio"),("raise","film")], "radio","film",(455,455,370)),
]

if __name__ == "__main__":
    ok = True
    for what, seq, h, top, rect in ROWS:
        got = show(seq); good = got == (h, top, rect); ok &= good
        print(("ok   " if good else "FAIL ") + f"{what:38s} {got}" + ("" if good else f"   expected {(h, top, rect)}"))
    import itertools
    names = list(CAST)
    casts = [c.split(",") for c in ("nav,radio,film", "nav,radio,climate", "nav,film,climate", "radio,film,climate",
             "radio,notes,climate", "nav,notes,weather", "radio,film,notes", "film,climate,weather",
             "nav,auto,climate", "radio,climate,weather", "nav,auto,radio")]
    if len(sys.argv) > 1: casts = [a.split(",") for a in sys.argv[1:]]      # e.g. check_model.py nav,radio,climate
    total = 0
    for cast in casts:
        n, e, bad, whole = explore(cast, limit=3000000)
        total += n
        print(f"cast {','.join(cast):32s} {n:8d} states {e:9d} steps whole={whole} broken={len(bad)}", flush=True)
        for b in bad: print("   ", b)
        ok &= not bad and whole
    print("states walked in all:", total, "ALL LAWS HOLD" if ok else "NOT OK")
    sys.exit(0 if ok else 1)
