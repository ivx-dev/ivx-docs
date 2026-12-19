"""Check the closed set of allowed IVX boundary ports in an Artheia netgraph."""

import json
import sys
from collections import Counter
from pathlib import Path


# Reviewed ownership is deliberately independent of the model being checked.
OWNERS = {
    "vehicle": "VehicleObserver",
    "rotary": "RotaryAdapter",
    "interaction": "InteractionBoundary",
    "audio": "AudioAuthority",
    "comfort": "ReadOnlyComfort",
    "native_ui": "NativeClient",
    "vehicle_port": "VehiclePlugin",
    "person": "NinaClient",
    "world": "SemanticWorld",
    "director": "MetisDirector",
    "journal": "CommandJournal",
    "music_port": "MusicBinding",
}

# Source port, destination port, interface, permitted messages.
ROUTES = [
    ("vehicle.samples", "interaction.speed", "SpeedFeed", ("SpeedObservation",)),
    ("rotary.presence", "interaction.presence", "PresenceFeed", ("RotaryPresence",)),
    ("rotary.right", "interaction.right", "AudioSteps", ("AudioStep",)),
    ("rotary.left", "interaction.left", "ComfortSteps", ("ComfortStep",)),
    ("interaction.volume", "audio.adjust", "VolumeRequests", ("AdjustMediaVolume",)),
    ("interaction.comfort", "comfort.request", "ComfortRequests", ("ComfortIntent",)),
    ("audio.confirmed", "rotary.audio_display", "VolumeFeedback", ("MediaVolumeState",)),
    ("comfort.denied", "rotary.comfort_display", "ComfortFeedback", ("ComfortUnavailable",)),
    ("native_ui.status", "interaction.status", "Availability", ("AvailabilityQuery", "AvailabilityReply")),
    ("vehicle.cabin", "vehicle_port.ambient", "AmbientFeed", ("AmbientSample",)),
    ("vehicle_port.reading", "world.temperature", "CabinReadings", ("CabinReading",)),
    ("person.request", "world.request", "MusicWishes", ("QuieterRequest",)),
    ("audio.music", "world.music", "MusicObservations", ("MusicObservation",)),
    ("world.consider", "director.frame", "DecisionFrames", ("QuieterFrame",)),
    ("director.hold", "world.withheld", "NonDispatch", ("Withheld",)),
    ("director.release", "journal.admit", "MusicAdmissions", ("AdmittedQuieter",)),
    ("journal.recorded", "music_port.command", "RecordedCommands", ("RecordedLowerMusic",)),
    ("music_port.lower", "audio.lower", "MusicRequests", ("LowerMusic",)),
    ("audio.receipt", "world.report", "ServiceReceipts", ("AudioReceipt",)),
    ("world.outcome", "person.result", "MusicOutcomes", ("QuieterOutcome",)),
]


def compare(label, expected, actual):
    want, found = Counter(expected), Counter(actual)
    if want != found:
        raise ValueError(f"{label} missing {list(want - found)}, unexpected {list(found - want)}")


def endpoint(port):
    return f"{port['prototype']}.{port['port']}"


def check(graph):
    composition, = graph["compositions"]
    if graph["package"] != "system.ivxreview" or composition["name"] != "CockpitBoundary":
        raise ValueError("Wrong boundary model")
    compare("nodes", OWNERS.values(), (n["name"] for n in graph["nodes"]))
    compare("owners", OWNERS.items(), ((p["name"], p["node"]) for p in composition["prototypes"]))
    compare("routes", ROUTES, (
        (endpoint(c["source"]), endpoint(c["target"]), c["interface"], tuple(c["messages"]))
        for c in composition["connections"]
    ))

    # Check every declared port, including unused ports. For clientServer the
    # graph uses 'in' for a required client and 'out' for a provided server.
    expected = []
    for source, target, interface, messages in ROUTES:
        query = interface == "Availability"
        family = "clientServer" if query else "senderReceiver"
        directions = ("in", "out") if query else ("out", "in")
        for port, direction in zip((source, target), directions):
            owner, name = port.split(".")
            expected.append((OWNERS[owner], name, direction, family, interface, messages))
    compare("ports", expected, (
        (n["name"], p["name"], p["direction"], p["family"], p["interface"], tuple(p["messages"]))
        for n in graph["nodes"] for p in n["ports"]
    ))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 check_model.py graph.json")
    check(json.loads(Path(sys.argv[1]).read_text()))
    print(f"Verified {len(OWNERS)} owners, {2 * len(ROUTES)} ports and {len(ROUTES)} routes")
