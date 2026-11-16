from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "data" / "kb"
CHUNKS_DIR = ROOT / "data" / "chunks"
CHROMA_DIR = ROOT / ".chroma"
CACHE_DIR = ROOT / ".cache"
