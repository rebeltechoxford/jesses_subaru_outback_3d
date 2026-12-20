"""Match the installed anatomy view. Keep older cradle guides for comparison only."""
from linked_sweep import load


def current_structure(folder):
    body = load(folder)
    old = [key for key in body if key.startswith('structure.pitch.')]
    assert len(old) == 18 and 'structure.pitch.eye' in old
    for key in old:
        del body[key]
    return body
