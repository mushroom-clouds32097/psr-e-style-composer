"""Real-time MIDI output playback engine decoupled from SFF1 binary I/O and GUI."""

from .backends import (
    FluidSynthBackend,
    MidiOutputBackend,
    RecordingMidiBackend,
    RtMidiBackend,
    is_fluidsynth_available,
    list_midi_output_ports,
)
from .chord_detect import detect_chord
from .midi_in import MidiInChordListener, list_midi_input_ports
from .player import NoteTransform, StylePlayer

__all__ = [
    "FluidSynthBackend",
    "MidiInChordListener",
    "MidiOutputBackend",
    "NoteTransform",
    "RecordingMidiBackend",
    "RtMidiBackend",
    "StylePlayer",
    "detect_chord",
    "is_fluidsynth_available",
    "list_midi_input_ports",
    "list_midi_output_ports",
]
