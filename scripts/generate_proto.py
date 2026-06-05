from pathlib import Path

from grpc_tools import protoc

ROOT = Path(__file__).resolve().parents[1]
PROTO = ROOT / "proto" / "vector_store.proto"
OUT = ROOT / "src" / "dvdb" / "proto"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    args = [
        "grpc_tools.protoc",
        f"-I{PROTO.parent}",
        f"--python_out={OUT}",
        f"--grpc_python_out={OUT}",
        str(PROTO),
    ]
    if protoc.main(args) != 0:
        raise SystemExit("protobuf generation failed")
    patch_imports(OUT / "vector_store_pb2_grpc.py")


def patch_imports(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        "import vector_store_pb2 as vector__store__pb2",
        "from . import vector_store_pb2 as vector__store__pb2",
    )
    path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
