"""Yamaha SFF1 CASM / CSEG / Sdec / Ctab binary parser and writer.

Binary layout confirmed directly against ``samples/reference.sty`` (8,991 bytes):
- ``CASM`` contains sequential ``CSEG`` sub-chunks (plus any unknown sub-chunks
  preserved verbatim as ``RawSubChunk``).
- Each ``CSEG`` contains:
  - ``Sdec``: ASCII section marker name (or comma-separated names).
  - One or more ``Ctab`` sub-chunks (27 bytes each in ``reference.sty``):
    - ``[0]``     ``source_channel``    (uint8, 0-indexed MIDI ch 0..15)
    - ``[1..8]``  ``name``              (8-byte ASCII, space-padded)
    - ``[9]``     ``dest_channel``      (uint8, 0-indexed style ch 0..15)
    - ``[10]``    ``editable``          (uint8, 0x00 = editable)
    - ``[11..12]`` ``note_mute``        (uint16 BE, 12 pitch-class bitmask, e.g. 0x0FFF)
    - ``[13..17]`` ``chord_mute``       (5 bytes, 40-bit BE chord-type bitmask)
    - ``[18]``    ``source_root``       (uint8, 0..11 = C..B)
    - ``[19]``    ``source_chord_type`` (uint8, SFF1 chord type ID)
    - ``[20]``    ``ntr``               (uint8: 0=Root Trans, 1=Root Fixed)
    - ``[21]``    ``ntt``               (uint8: low 7 bits NTT, bit 7 = Bass On)
    - ``[22]``    ``high_key``          (uint8, 0..11 = C..B)
    - ``[23]``    ``note_low``          (uint8, 0..127)
    - ``[24]``    ``note_high``         (uint8, 0..127)
    - ``[25]``    ``rtr``               (uint8, retrigger rule)
    - ``[26]``    ``extra``             (uint8, trailing byte; 0x00 in reference.sty)

Any extra bytes beyond 27 (or non-standard ``Ctab`` payloads shorter than 27 bytes)
are preserved verbatim so no data is ever silently dropped on round-trip.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import struct
from typing import Any

from .chunks import read_chunks, write_chunk
from .constants import STANDARD_CTAB_LENGTH

CTAB_PREFIX_STRUCT = struct.Struct(">B8sBBH5sBBBBBBBBB")  # 27 bytes exact


@dataclass(frozen=True, slots=True)
class RawSubChunk:
    """An unrecognized CASM or CSEG sub-chunk preserved verbatim."""

    tag: bytes
    payload: bytes

    def to_dict(self) -> dict[str, Any]:
        return {
            "kind": "raw",
            "tag": self.tag.decode("ascii", errors="replace"),
            "tag_hex": self.tag.hex(" "),
            "payload_hex": self.payload.hex(" "),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RawSubChunk:
        if "tag_hex" in data and data["tag_hex"]:
            tag = bytes.fromhex(str(data["tag_hex"]))
        else:
            tag = str(data["tag"]).encode("ascii")
        payload_hex = str(data.get("payload_hex", ""))
        return cls(tag=tag, payload=bytes.fromhex(payload_hex) if payload_hex else b"")


@dataclass(frozen=True, slots=True)
class CtabEntry:
    """Decoded 27-byte SFF1 ``Ctab`` channel assignment table entry.

    If a non-standard ``Ctab`` shorter than 27 bytes is encountered, ``raw_bytes``
    holds the verbatim payload and ``is_standard`` is ``False``. If longer than
    27 bytes, ``extra_bytes`` preserves all trailing bytes beyond offset 26.
    """

    source_channel: int = 0
    name: str = "        "
    dest_channel: int = 0
    editable: int = 0
    note_mute: int = 0x0FFF
    chord_mute: bytes = bytes.fromhex("03ffffffff")
    source_root: int = 0
    source_chord_type: int = 0
    ntr: int = 0
    ntt: int = 0
    high_key: int = 0
    note_low: int = 0
    note_high: int = 127
    rtr: int = 1
    extra: int = 0
    extra_bytes: bytes = b""
    name_raw: bytes | None = None
    raw_bytes: bytes | None = None

    @property
    def is_standard(self) -> bool:
        """True when parsed from a standard >=27-byte Ctab layout."""
        return self.raw_bytes is None

    def encode(self) -> bytes:
        """Serialize this ``CtabEntry`` back to raw ``Ctab`` payload bytes."""
        if self.raw_bytes is not None:
            return self.raw_bytes
        if len(self.chord_mute) != 5:
            raise ValueError(f"Ctab chord_mute must be exactly 5 bytes, got {len(self.chord_mute)}")
        if self.name_raw is not None:
            name_bytes = self.name_raw
        else:
            name_bytes = self.name.encode("ascii")[:8].ljust(8, b" ")
        if len(name_bytes) != 8:
            raise ValueError(f"Ctab name must be exactly 8 bytes, got {len(name_bytes)}")
        packed = CTAB_PREFIX_STRUCT.pack(
            self.source_channel,
            name_bytes,
            self.dest_channel,
            self.editable,
            self.note_mute,
            self.chord_mute,
            self.source_root,
            self.source_chord_type,
            self.ntr,
            self.ntt,
            self.high_key,
            self.note_low,
            self.note_high,
            self.rtr,
            self.extra,
        )
        return packed + self.extra_bytes

    @classmethod
    def decode(cls, payload: bytes) -> CtabEntry:
        """Decode a raw ``Ctab`` sub-chunk payload."""
        if len(payload) < STANDARD_CTAB_LENGTH:
            return cls(raw_bytes=payload)
        (
            source_channel,
            name_raw,
            dest_channel,
            editable,
            note_mute,
            chord_mute,
            source_root,
            source_chord_type,
            ntr,
            ntt,
            high_key,
            note_low,
            note_high,
            rtr,
            extra,
        ) = CTAB_PREFIX_STRUCT.unpack_from(payload, 0)
        try:
            name = name_raw.decode("ascii")
            saved_name_raw: bytes | None = None
        except UnicodeDecodeError:
            name = name_raw.decode("ascii", errors="replace")
            saved_name_raw = name_raw
        return cls(
            source_channel=source_channel,
            name=name,
            dest_channel=dest_channel,
            editable=editable,
            note_mute=note_mute,
            chord_mute=chord_mute,
            source_root=source_root,
            source_chord_type=source_chord_type,
            ntr=ntr,
            ntt=ntt,
            high_key=high_key,
            note_low=note_low,
            note_high=note_high,
            rtr=rtr,
            extra=extra,
            extra_bytes=payload[STANDARD_CTAB_LENGTH:],
            name_raw=saved_name_raw,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a human-readable, lossless JSON-compatible dictionary."""
        if self.raw_bytes is not None:
            return {"kind": "ctab_raw", "raw_hex": self.raw_bytes.hex(" ")}
        out: dict[str, Any] = {
            "kind": "ctab",
            "source_channel": self.source_channel,
            "name": self.name,
            "dest_channel": self.dest_channel,
            "editable": self.editable,
            "note_mute_hex": f"{self.note_mute:04x}",
            "chord_mute_hex": self.chord_mute.hex(" "),
            "source_root": self.source_root,
            "source_chord_type": self.source_chord_type,
            "ntr": self.ntr,
            "ntt": self.ntt,
            "high_key": self.high_key,
            "note_low": self.note_low,
            "note_high": self.note_high,
            "rtr": self.rtr,
            "extra": self.extra,
        }
        if self.name_raw is not None:
            out["name_raw_hex"] = self.name_raw.hex(" ")
        if self.extra_bytes:
            out["extra_bytes_hex"] = self.extra_bytes.hex(" ")
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CtabEntry:
        """Deserialize from JSON dictionary representation."""
        if data.get("kind") == "ctab_raw":
            return cls(raw_bytes=bytes.fromhex(str(data["raw_hex"])))
        name_raw = bytes.fromhex(str(data["name_raw_hex"])) if data.get("name_raw_hex") else None
        extra_bytes = (
            bytes.fromhex(str(data["extra_bytes_hex"])) if data.get("extra_bytes_hex") else b""
        )
        return cls(
            source_channel=int(data["source_channel"]),
            name=str(data["name"]),
            dest_channel=int(data["dest_channel"]),
            editable=int(data["editable"]),
            note_mute=int(str(data["note_mute_hex"]).replace(" ", ""), 16),
            chord_mute=bytes.fromhex(str(data["chord_mute_hex"])),
            source_root=int(data["source_root"]),
            source_chord_type=int(data["source_chord_type"]),
            ntr=int(data["ntr"]),
            ntt=int(data["ntt"]),
            high_key=int(data["high_key"]),
            note_low=int(data["note_low"]),
            note_high=int(data["note_high"]),
            rtr=int(data["rtr"]),
            extra=int(data["extra"]),
            extra_bytes=extra_bytes,
            name_raw=name_raw,
        )


@dataclass(slots=True)
class CsegEntry:
    """A single ``CSEG`` segment inside ``CASM``, preserving sub-chunk order."""

    items: list[tuple[str, str | bytes | CtabEntry | RawSubChunk]] = field(default_factory=list)
    trailing_bytes: bytes = b""

    @property
    def section_names(self) -> list[str]:
        """Return section names declared in all ``Sdec`` sub-chunks of this ``CSEG``."""
        names: list[str] = []
        for kind, value in self.items:
            if kind == "Sdec":
                text = value.decode("ascii", errors="replace") if isinstance(value, bytes) else str(value)
                names.extend(part.strip() for part in text.split(",") if part.strip())
        return names

    @property
    def ctabs(self) -> list[CtabEntry]:
        """Return all decoded ``Ctab`` entries in order."""
        return [value for kind, value in self.items if kind == "Ctab" and isinstance(value, CtabEntry)]

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dict preserving exact sub-chunk order."""
        serialized_items: list[dict[str, Any]] = []
        for kind, value in self.items:
            if kind == "Sdec":
                if isinstance(value, bytes):
                    serialized_items.append({"kind": "sdec", "raw_hex": value.hex(" ")})
                else:
                    serialized_items.append({"kind": "sdec", "text": value})
            elif kind == "Ctab" and isinstance(value, CtabEntry):
                serialized_items.append(value.to_dict())
            elif isinstance(value, RawSubChunk):
                serialized_items.append(value.to_dict())
            else:
                raise ValueError(f"Unexpected CSEG item: {kind!r} -> {type(value).__name__}")
        out: dict[str, Any] = {"items": serialized_items}
        if self.trailing_bytes:
            out["trailing_hex"] = self.trailing_bytes.hex(" ")
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CsegEntry:
        """Deserialize a ``CsegEntry`` from a JSON dict."""
        items: list[tuple[str, str | bytes | CtabEntry | RawSubChunk]] = []
        for entry in data.get("items", []):
            kind = entry.get("kind")
            if kind == "sdec":
                if "raw_hex" in entry:
                    items.append(("Sdec", bytes.fromhex(str(entry["raw_hex"]))))
                else:
                    items.append(("Sdec", str(entry["text"])))
            elif kind in ("ctab", "ctab_raw"):
                items.append(("Ctab", CtabEntry.from_dict(entry)))
            elif kind == "raw":
                raw = RawSubChunk.from_dict(entry)
                items.append((raw.tag.decode("ascii", errors="replace"), raw))
            else:
                raise ValueError(f"Unknown CSEG JSON item kind: {kind!r}")
        trailing_hex = str(data.get("trailing_hex", ""))
        return cls(items=items, trailing_bytes=bytes.fromhex(trailing_hex) if trailing_hex else b"")


@dataclass(slots=True)
class CasmChunk:
    """Top-level ``CASM`` chunk holding ordered ``CSEG`` and any unknown sub-chunks."""

    entries: list[CsegEntry | RawSubChunk] = field(default_factory=list)
    trailing_bytes: bytes = b""

    @property
    def segments(self) -> list[CsegEntry]:
        """Return only the ``CSEG`` segments in order."""
        return [entry for entry in self.entries if isinstance(entry, CsegEntry)]

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dict."""
        serialized: list[dict[str, Any]] = []
        for entry in self.entries:
            if isinstance(entry, CsegEntry):
                serialized.append({"kind": "cseg", **entry.to_dict()})
            else:
                serialized.append(entry.to_dict())
        out: dict[str, Any] = {"entries": serialized}
        if self.trailing_bytes:
            out["trailing_hex"] = self.trailing_bytes.hex(" ")
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CasmChunk:
        """Deserialize from a JSON-compatible dict."""
        entries: list[CsegEntry | RawSubChunk] = []
        for item in data.get("entries", []):
            kind = item.get("kind")
            if kind == "cseg":
                entries.append(CsegEntry.from_dict(item))
            elif kind == "raw":
                entries.append(RawSubChunk.from_dict(item))
            else:
                raise ValueError(f"Unknown CASM JSON entry kind: {kind!r}")
        trailing_hex = str(data.get("trailing_hex", ""))
        return cls(entries=entries, trailing_bytes=bytes.fromhex(trailing_hex) if trailing_hex else b"")


def decode_casm(payload: bytes) -> CasmChunk:
    """Parse a raw ``CASM`` chunk payload into a ``CasmChunk`` structure."""
    sub_chunks, trailing = read_chunks(payload, allow_trailing=True)
    entries: list[CsegEntry | RawSubChunk] = []
    for chunk in sub_chunks:
        if chunk.tag == b"CSEG":
            entries.append(_decode_cseg(chunk.payload))
        else:
            entries.append(RawSubChunk(tag=chunk.tag, payload=chunk.payload))
    return CasmChunk(entries=entries, trailing_bytes=trailing)


def _decode_cseg(payload: bytes) -> CsegEntry:
    sub_chunks, trailing = read_chunks(payload, allow_trailing=True)
    items: list[tuple[str, str | bytes | CtabEntry | RawSubChunk]] = []
    for chunk in sub_chunks:
        if chunk.tag == b"Sdec":
            try:
                items.append(("Sdec", chunk.payload.decode("ascii")))
            except UnicodeDecodeError:
                items.append(("Sdec", chunk.payload))
        elif chunk.tag == b"Ctab":
            items.append(("Ctab", CtabEntry.decode(chunk.payload)))
        else:
            items.append((chunk.tag_str, RawSubChunk(tag=chunk.tag, payload=chunk.payload)))
    return CsegEntry(items=items, trailing_bytes=trailing)


def encode_casm(casm: CasmChunk) -> bytes:
    """Serialize a ``CasmChunk`` back into raw ``CASM`` payload bytes."""
    parts: list[bytes] = []
    for entry in casm.entries:
        if isinstance(entry, CsegEntry):
            parts.append(write_chunk(b"CSEG", _encode_cseg(entry)))
        else:
            parts.append(write_chunk(entry.tag, entry.payload))
    if casm.trailing_bytes:
        parts.append(casm.trailing_bytes)
    return b"".join(parts)


def _encode_cseg(cseg: CsegEntry) -> bytes:
    parts: list[bytes] = []
    for kind, value in cseg.items:
        if kind == "Sdec":
            body = value if isinstance(value, bytes) else str(value).encode("ascii")
            parts.append(write_chunk(b"Sdec", body))
        elif kind == "Ctab" and isinstance(value, CtabEntry):
            parts.append(write_chunk(b"Ctab", value.encode()))
        elif isinstance(value, RawSubChunk):
            parts.append(write_chunk(value.tag, value.payload))
        else:
            raise ValueError(f"Cannot encode CSEG item {kind!r} of type {type(value).__name__}")
    if cseg.trailing_bytes:
        parts.append(cseg.trailing_bytes)
    return b"".join(parts)
