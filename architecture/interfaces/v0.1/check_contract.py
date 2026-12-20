"""Normalize the generated graph and descriptors for independent review."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory


def descriptors(directory):
    data = descriptor_pb2.FileDescriptorSet()
    data.ParseFromString((directory / "model.pb").read_bytes())
    return data.file


def messages(directory):
    pool = descriptor_pool.DescriptorPool()
    types = SimpleNamespace()
    for file in descriptors(directory):
        pool.Add(file)
        for msg in file.message_type:
            desc = pool.FindMessageTypeByName(file.package + "." + msg.name)
            if hasattr(message_factory, "GetMessageClass"):
                cls = message_factory.GetMessageClass(desc)
            else:
                cls = message_factory.MessageFactory(pool).GetPrototype(desc)
            setattr(types, msg.name, cls)
        for enum in file.enum_type:
            for value in enum.value:
                setattr(types, value.name, value.number)
    return types


def service_id(name):
    # Theia RemoteCodec, nanopb spelling for this package only.
    value = 5381
    for byte in name.replace(".", "_").encode("ascii"):
        value = (value * 33 + byte) & 0xffff
    return value


def manifest(directory):
    graph = json.loads((directory / "graph.json").read_text())
    composition, = graph["compositions"]
    package = graph["package"]
    lines = [f"package {package} {composition['name']}"]
    for node in graph["nodes"]:
        for port in node["ports"]:
            lines.append("port {}.{} {} {} {} {}".format(
                node["name"], port["name"], port["direction"], port["family"],
                port["interface"], " ".join(port["messages"])))
    for item in composition["prototypes"]:
        lines.append(f"owner {item['name']} {item['node']}")
    for edge in composition["connections"]:
        ends = [edge[k]["prototype"] + "." + edge[k]["port"] for k in ("source", "target")]
        lines.append("route " + " ".join(ends + [edge["interface"]] + edge["messages"]))

    ids = set()
    for file in descriptors(directory):
        if file.package != package or file.syntax != "proto3":
            raise ValueError(file.name)
        for enum in file.enum_type:
            values = [f"{v.number}={v.name}" for v in enum.value]
            lines.append("enum " + enum.name + " " + " ".join(values))
        for msg in file.message_type:
            code = service_id(package + "." + msg.name)
            if not code or code in ids:
                raise ValueError(f"unusable dispatch ID for {msg.name}")
            ids.add(code)
            fields = []
            for f in msg.field:
                if f.label != f.LABEL_OPTIONAL or f.HasField("oneof_index"):
                    raise ValueError("review profile supports only singular fields")
                kind = f.type_name or f.Type.Name(f.type).removeprefix("TYPE_").lower()
                fields.append(f"{f.number}={f.name}/{kind}")
            fields += [f"reserved={r.start}..{r.end-1}" for r in msg.reserved_range]
            lines.append(f"message {msg.name} 0x{code:04x} " + " ".join(fields))
    return "\n".join(sorted(lines))


if __name__ == "__main__":
    print(manifest(Path(sys.argv[1])))
