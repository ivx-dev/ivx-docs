"""Model checks for rulings D4-D8, D10 and the amendments D4a and D6a, over a
generated graph and descriptors.

Each check raises AssertionError when the profile does not implement the ruling.
They take a directory as check.sh writes it (graph.json, model.pb), so the same
checks run on v0.2, where they pass, and on v0.1, where each one fails
(v01_check.py).
"""
import json
from types import SimpleNamespace

from check_contract import descriptors


def model(directory):
    graph = json.loads((directory / "graph.json").read_text())
    composition, = graph["compositions"]
    files = list(descriptors(directory))
    family = {(p["name"], q["name"]): q["family"] for p in graph["nodes"] for q in p["ports"]}
    prototypes = {x["name"]: x["node"] for x in composition["prototypes"]}
    return SimpleNamespace(
        families=[family.get((prototypes.get(e["source"]["prototype"]), e["source"]["port"]))
                  for e in composition["connections"]],
        messages={m.name: [f.name for f in m.field] for f in files for m in f.message_type},
        enums={e.name: [v.name for v in e.value] for f in files for e in f.enum_type},
        routes=[(e["source"]["prototype"] + "." + e["source"]["port"],
                 e["target"]["prototype"] + "." + e["target"]["port"], tuple(e["messages"]))
                for e in composition["connections"]])


def d4(m):
    """L8 delivers grants and withdrawals to the service on a port of their own."""
    routes = [r for r in m.routes if r[0].startswith("policy.") and r[1].startswith("radio.")]
    assert any({"ServiceGrant", "GrantWithdrawn"} <= set(r[2]) for r in routes), \
        f"no route from L8 to the Radio carries a grant and its withdrawal: {routes}"


def d4a(m):
    """A message type rides one connection only: Theia dispatches by type and
    names a broadcast group by the type alone. Every type of a senderReceiver
    route counts, and the request of a clientServer route; a call's reply comes
    back on the call's own correlation and does not count."""
    seen = {}
    for (source, target, carried), family in zip(m.routes, m.families):
        assert family in ("senderReceiver", "clientServer"), f"unknown family for {source}: {family}"
        for name in (carried if family == "senderReceiver" else carried[:1]):
            seen.setdefault(name, []).append(f"{source}->{target}")
    shared = {k: v for k, v in seen.items() if len(v) > 1}
    assert not shared, f"message types on more than one connection: {shared}"


def d5(m):
    """TuneStep carries the range of accumulated turns, not one sequence."""
    fields = m.messages["TuneStep"]
    assert {"first_sequence", "last_sequence"} <= set(fields) and "sequence" not in fields, fields


def d6(m):
    """Turns and receipts share one route and one message type, which carries a
    stream sequence stamped by the host (D6, D6a)."""
    stream = [r for r in m.routes if r[0] == "host.input"]
    assert len(stream) == 1 and len(stream[0][2]) == 1, f"host stream: {stream}"
    fields = set(m.messages[stream[0][2][0]])
    need = {"stream_sequence", "kind", "sequence", "detents", "through_sequence", "binding_revision"}
    assert need <= fields, f"{stream[0][2][0]} lacks {sorted(need - fields)}"


def d7(m):
    """L7 can say DEFERRED, and L8 can withdraw an offer from L7."""
    assert "DEFERRED" in m.enums["Reason"], m.enums["Reason"]
    assert any("BindingWithdrawn" in r[2] for r in m.routes
               if r[0].startswith("policy.") and r[1].startswith("shell.")), "no withdrawal to L7"


def d8(m):
    """One name per exchange: the L8 to L7 offer is BindingDescriptor."""
    assert "BindingDescriptor" in m.messages and "BindingDecision" not in m.messages, \
        sorted(m.messages)


def d10(m):
    """ZoomStep is not fenced by the radio's scope."""
    left = {"service_epoch", "provider_session", "catalog_revision"} & set(m.messages["ZoomStep"])
    assert not left, f"ZoomStep still carries {sorted(left)}"


MODEL = {"D4": d4, "D4a": d4a, "D5": d5, "D6": d6, "D7": d7, "D8": d8, "D10": d10}
