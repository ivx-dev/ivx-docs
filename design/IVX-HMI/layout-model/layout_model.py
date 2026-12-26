#!/usr/bin/env python3
"""The layout's algebra (IVX-HMI 20.11e), as a model that can be run.
Not product code: a reference to check the laws and the tables against, over every reachable state.
State = facts. phi(state) = what is shown. Events change facts; only a person's event changes a wish."""
import sys
from collections import deque

# The product's list: what a plugin says of itself.  prio: 2 = first, 1 = second, 0 = none.
CAST = {
    "nav":     dict(reach="left", prio=2, kind="returns", waiver=False, parked_only=False),
    "auto":    dict(reach="left", prio=2, kind="returns", waiver=False, parked_only=False),
    "radio":   dict(reach="left", prio=1, kind="stays",   waiver=True,  parked_only=False),
    "film":    dict(reach="left", prio=1, kind="stays",   waiver=False, parked_only=True),
    "notes":   dict(reach="left", prio=0, kind="stays",   waiver=False, parked_only=False),
    "climate": dict(reach="full", prio=0, kind="stays",   waiver=False, parked_only=False),
    "weather": dict(reach="card", prio=0, kind="stays",   waiver=False, parked_only=False),
}
SCREEN, NINA = 1280, 370

def init():
    return dict(views={}, yielded=frozenset(), notnow=None, busy=False, call=False,
                parked=True, wn=1, home_a=0, clock=1)

def allowed(s, p):
    return s["parked"] or not CAST[p]["parked_only"]

def claimants(s):
    return [p for p in s["views"] if CAST[p]["reach"] == "left" and p not in s["yielded"] and allowed(s, p)]

def key(s, p):                                   # the seat's order: priority, then who was first
    return (CAST[p]["prio"], -s["views"][p][0])

def phi(s):
    C = claimants(s)
    h = max(C, key=lambda p: key(s, p)) if C else None
    desk = [p for p in s["views"] if p != h and p not in s["yielded"] and allowed(s, p)]
    top, top_a = "home", s["home_a"]
    for p in desk:                               # the desk's order: what was turned to last
        if s["views"][p][1] > top_a:
            top, top_a = p, s["views"][p][1]
    if h is None:
        left = 0
    else:
        bounds = [s["views"][h][2]]
        if s["busy"] and top != "home": bounds.append(1)                     # (a) attention in the middle
        if s["call"]: bounds.append(1)                                       # a call
        if s["notnow"] == h: bounds.append(0)                                # (c) the person's "not now"
        if CAST[h]["waiver"] and top != "home" and CAST[top]["reach"] == "full" and top_a > s["views"][h][0]:
            bounds.append(0)                                                 # (d) its own on_full: fold
        left = min(bounds)
    nina = min(s["wn"], 0 if left == 3 else 1)                               # pushed by the left at 3
    W = SCREEN - NINA * nina
    lw = min(left, 2) * W // 2
    return dict(holder=h, top=top, left=left, nina=nina, rect=(lw, W - lw, NINA * nina))

def canon(s):
    vals = sorted({s["home_a"]} | {x for v in s["views"].values() for x in v[:2]})
    r = {v: i for i, v in enumerate(vals)}
    left = lambda p: CAST[p]["reach"] == "left"
    return (tuple(sorted((p, r[c] if left(p) else 0, r[a], w if left(p) else 1) for p, (c, a, w) in s["views"].items())), tuple(sorted(s["yielded"])),
            s["notnow"], s["busy"], s["call"], s["parked"], s["wn"], r[s["home_a"]])

def step(s, ev):
    """One event. Returns the new state, or None when the event is refused (nothing changes)."""
    kind, arg = ev
    before = phi(s)
    h = before["holder"]
    n = dict(s, views=dict(s["views"]))
    t = s["clock"]; n["clock"] = t + 2
    person_opening = False
    if kind == "open" and arg not in s["views"]:
        n["views"][arg] = (t, t, 1); n["busy"] = True; person_opening = True
    elif kind in ("open", "raise"):
        if arg not in s["views"]: return None
        c, a, w = s["views"][arg]
        if arg in s["yielded"]:
            n["yielded"] = s["yielded"] - {arg}; n["views"][arg] = (t, t, w); person_opening = True
        elif arg == h:
            if s["notnow"] != h: return None if kind == "raise" else None
            n["notnow"] = None
        else:
            n["views"][arg] = (c, t, w)
        n["busy"] = True
    elif kind == "close":
        if arg not in s["views"]: return None
        del n["views"][arg]; n["yielded"] = s["yielded"] - {arg}
        if s["notnow"] == arg or before["top"] == arg: n["notnow"] = None
        n["busy"] = True
    elif kind == "home":
        n["home_a"] = t; n["busy"] = True
    elif kind == "touch":
        if s["busy"]: return None
        n["busy"] = True
    elif kind == "quiet":                         # T seconds without a touch or a word
        if not s["busy"] and s["notnow"] is None: return None
        n["busy"] = False; n["notnow"] = None
    elif kind == "urgent":                        # a turn ahead cannot wait
        if s["notnow"] is None: return None
        n["notnow"] = None
    elif kind == "call":
        if s["call"] == arg: return None
        n["call"] = arg
    elif kind == "car":
        if s["parked"] == arg: return None
        n["parked"] = arg
    elif kind == "nina":                          # a step on Nina, on her sign, or on the middle
        if s["wn"] == arg: return None
        n["wn"] = arg
    elif kind == "corner":                        # the small button in the left window's corner
        if h is None or before["left"] == 0: return None
        if CAST[h]["kind"] == "stays": n["yielded"] = s["yielded"] | {h}
        else: n["notnow"] = h
        n["busy"] = True
    elif kind == "left":                          # a step on the left window: +1 larger, -1 smaller
        if h is None or before["left"] == 0: return None
        c, a, w = s["views"][h]; shown = before["left"]
        if arg > 0:
            if shown < w:                         # held under the wish: the step ends the attention's hold
                if not (s["busy"] and before["top"] != "home") or s["call"]: return None
                n["busy"] = False; n["views"][h] = (c, a, shown + 1)      # one step for one swipe
            else:
                if w == 3 or s["call"]: return None
                if w == 2 and s["wn"] == 0: return None       # nothing left to take
                n["views"][h] = (c, a, w + 1); n["busy"] = False
        else:
            if shown == 1:
                if CAST[h]["prio"] == 2: return None          # no swipe takes navigation off
                n["yielded"] = s["yielded"] | {h}; n["views"][h] = (c, a, 1)
            else:
                n["views"][h] = (c, a, shown - 1)
            # a step smaller says nothing of where the attention is
    else:
        raise ValueError(ev)
    if person_opening:
        after = phi(n)
        # What a person's opening takes the seat from comes up in the middle (its card, opened).
        if h is not None and h in n["views"] and after["holder"] != h and h in claimants(n):
            c, a, w = n["views"][h]; n["views"][h] = (c, t, w)
        # Whom the person puts on the seat stays before those whose picture is forbidden just now:
        # one of the same or a lower priority that comes back finds the seat taken.
        if after["holder"] == arg:
            for p, (c, a, w) in list(n["views"].items()):
                if (p != arg and CAST[p]["reach"] == "left" and p not in n["yielded"] and not allowed(n, p)
                        and CAST[p]["prio"] <= CAST[arg]["prio"] and c < t):
                    n["views"][p] = (t + 1, a, w)
    return n

def events():
    ev = [("home", None), ("touch", None), ("quiet", None), ("urgent", None), ("corner", None),
          ("left", 1), ("left", -1), ("nina", 0), ("nina", 1),
          ("call", True), ("call", False), ("car", True), ("car", False)]
    for p in CAST:
        ev += [("open", p), ("raise", p), ("close", p)]
    return ev

def run(seq, s=None):
    s = s or init()
    for ev in seq:
        n = step(s, ev)
        s = n if n is not None else s
    return s

if __name__ == "__main__":
    s = run([("open", "radio"), ("open", "nav")])
    print(phi(s))
