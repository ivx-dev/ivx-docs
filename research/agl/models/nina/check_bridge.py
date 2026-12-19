"""Cross-check the study against Nina's reader, VSS, Artheia and Metis."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import yaml
from google.protobuf import descriptor_pb2 as pb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "perotheia"))
import check_model


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def check_binding(binding, catalog, graph, schema, port, music):
    check_model.check(graph)
    source = binding["observation"]
    signal = {"children": catalog}
    for key in source["path"].split("."):
        signal = signal["children"][key]
    require(source["path"] == "Vehicle.Cabin.HVAC.AmbientAirTemperature"
            and source["field"] == "FIELD_VALUE", "Only the observed cabin air value is permitted")
    require((signal["type"], signal["datatype"], signal["unit"]) ==
            ("sensor", "float", "Celsius") and source["unit"] == signal["unit"], "VSS mismatch")
    routes = {check_model.endpoint(c["source"]): c["messages"]
              for c in graph["compositions"][0]["connections"]}
    fields = {m.name: {f.name: f.type for f in m.field}
              for file in schema.file for m in file.message_type}

    def preserve(original, projected, omit=()):
        for name, kind in fields[original].items():
            if name not in omit:
                require(fields[projected].get(name) == kind, f"{projected} lost {original}.{name}")

    preserve("AmbientSample", "CabinReading")
    preserve("QuieterRequest", "QuieterFrame")
    preserve("QuieterFrame", "AdmittedQuieter", omit=("music_quality",))
    preserve("AdmittedQuieter", "RecordedLowerMusic")
    preserve("RecordedLowerMusic", "LowerMusic", omit=("observed_percent",))

    for edge, message in [("ingress", "AmbientSample"), ("projection", "CabinReading")]:
        require(routes[source[edge]] == [message], f"Wrong {edge} message")
        require(fields[message][source["value"]] == pb.FieldDescriptorProto.TYPE_FLOAT, "Expected float")
    require(fields["CabinReading"][source["scope"]] == pb.FieldDescriptorProto.TYPE_UINT64
            and source["scope"] == "vehicle_ref", "Missing vehicle scope")
    require(port["values"] == {source["sensor"]: {"quality": "temperature", "sphere": "here"}},
            "Wrong semantic projection")
    action = binding["delegation"]
    require(not port["offers"] and not port["own"], "Vehicle binding must remain read-only")
    require(action["domain"] == "devices/music" and action["verb"] == "QUIETER"
            and music["offers"][action["verb"]] == {"deed": "lower", "class": "music"},
            "Unexpected Nina music operation")
    for step, message in [("admission", "AdmittedQuieter"), ("recorded", "RecordedLowerMusic"),
                          ("operation", "LowerMusic"), ("receipt", "AudioReceipt"),
                          ("observation", "MusicObservation")]:
        require(routes[action[step]] == [message], f"Wrong {step} message")


def check_cases(compiler):
    rules = (HERE / "delegation.llp").read_text().split("#init", 1)[0]
    # One act tick or one later feedback tick. Admission and causality are inputs.
    cases = [
        ("current(a)", 0, 0),
        ("now pending(a) current(a)", 0, 0),
        ("now pending(a) current(a) admitted(b)", 0, 0),
        ("now pending(a) admitted(a)", 0, 0),
        ("now now pending(a) current(a) admitted(a) admitted(a)", 1, 0),
        ("waiting(a) accepted(a)", 0, 0),
        ("waiting(a) lower_observed(a)", 0, 0),
        ("waiting(a) accepted(a) lower_observed(b)", 0, 0),
        ("waiting(a) accepted(a) lower_observed(a)", 0, 1),
    ]
    with tempfile.TemporaryDirectory() as folder:
        case = Path(folder) / "case.llp"
        for inputs, issued, confirmed in cases:
            tokens = inputs.split()
            facts = "".join(f"#init {t} {tokens.count(t)}\n" for t in sorted(set(tokens)))
            case.write_text(rules + facts + "#steps 5\n#query dispatched(a)\n#query confirmed(a)\n")
            result = subprocess.check_output([compiler, "--run", str(case)], text=True)
            require(result.count("lower_music[T=a]") == issued and f"Q dispatched(a) {issued}/1" in result
                    and f"Q confirmed(a) {confirmed}/1" in result, f"{inputs}\n{result}")
    print(f"Verified {len(cases)} finite Metis cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("narratives", "catalog", "graph", "descriptor"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.narratives.resolve()))
    from ontology import ports

    subprocess.run([sys.executable, "ontology/ports.py", "--check", str(HERE), "devices/music"],
                   cwd=args.narratives, check=True)
    check_binding(yaml.safe_load((HERE / "binding.yaml").read_text()),
                  json.loads(args.catalog.read_text()), json.loads(args.graph.read_text()),
                  pb.FileDescriptorSet.FromString(args.descriptor.read_bytes()), ports.read(HERE),
                  ports.read(args.narratives / "devices/music"))
    print("Verified VSS, typed routes, payloads and Nina vocabulary")
    check_cases(os.environ["METISC"])
