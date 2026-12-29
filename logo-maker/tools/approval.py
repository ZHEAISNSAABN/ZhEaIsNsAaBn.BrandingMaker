"""One rule for what counts as the user's approval.

Shared by run.py (records), the enforcement hook (witnesses) and
gate_validator.py (checks), so the three can never disagree.

- A tap approves only through the option the recorded picker
  marked `approve`, and only when the question the user saw is that
  recorded picker (same question text, same option labels).
- A typed reply approves only when all of it is a plain yes, or it
  is the approve label itself. "ok but change the name" is not one.
"""
import hashlib
import json
import re
import unicodedata

# event kind -> decisions of the picker that asks for it
KIND_DECISIONS = {
    "provisional_acceptance": {"provisional-acceptance"},
    "brief_signoff": {"brief-signoff"},
    "depth_permission": {"beyond-depth-8"},
    "selection": {"select-finalist", "finalist", "selection"},
}
APPROVE_DECISIONS = {"provisional-acceptance", "brief-signoff",
                     "beyond-depth-8"}

_RECOMMENDED = re.compile(r"\s*\(recommended\)\s*$", re.IGNORECASE)
_YES = ("yes yeah yep sure ok okay approve approved accept accepted "
        "proceed confirm confirmed signed agree agreed continue good "
        "go lgtm تمام موافق موافقة أيوه ايوه أيوة ايوة نعم ماشي كمل "
        "اوك أوك يلا \U0001f44d \u2705").split()
_YES_PHRASES = ("sign off", "do it", "looks good")
_FILLER = ("please thanks thank it this that all the brief ahead "
           "deeper provisional provisionally great perfect "
           "من فضلك شكرا").split()
_YES_REPLY = _YES + [
    word for phrase in _YES_PHRASES for word in phrase.split()] \
    + _FILLER


def _words(text):
    normalized = unicodedata.normalize("NFC", str(text or ""))
    return re.sub(r"[\s.,!،:;\ufe0f]+", " ",
                  normalized).strip().casefold()


def plain_label(text):
    """Label without the "(Recommended)" tag hosts like to add."""
    normalized = unicodedata.normalize("NFC", str(text or ""))
    return _RECOMMENDED.sub("", " ".join(normalized.split()))


def picker_sha256(question, labels):
    """Identity of one question as the user saw it."""
    body = json.dumps([plain_label(question),
                       sorted(plain_label(label) for label in labels)],
                      ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()


def event_picker_sha256(picker):
    return picker_sha256(picker.get("title"), [
        option.get("label") for option in picker.get("options") or []
        if isinstance(option, dict)])


def starts_with_yes(text):
    words = _words(text)
    return words.split(" ")[0] in _YES or any(
        words.startswith(phrase) for phrase in _YES_PHRASES)


def is_plain_yes(text):
    """The whole reply is a yes; any other word means ask again."""
    return starts_with_yes(text) and all(
        word in _YES_REPLY for word in _words(text).split(" "))


def approve_label(picker):
    """The one option marked approve, or "" when there is not one."""
    marked = [option for option in picker.get("options") or []
              if isinstance(option, dict)
              and option.get("approve") is True]
    if len(marked) != 1 or not starts_with_yes(marked[0].get("label")):
        return ""
    return plain_label(marked[0].get("label"))


def candidate_label(picker, candidate):
    """Label of the option that shows this candidate, or ""."""
    for option in picker.get("options") or []:
        label = plain_label(option.get("label"))
        ref = str(option.get("candidate")
                  or option.get("ref") or "").strip()
        if not ref:
            match = re.match(r"([A-Za-z0-9]+)\b", label)
            ref = match.group(1) if match else ""
        if ref and ref == str(candidate or "").strip():
            return label
    return ""


def expected_label(event_kind, picker, candidate=""):
    """The one label whose tap records this event."""
    if event_kind == "selection":
        return candidate_label(picker, candidate)
    return approve_label(picker)


def latest_picker(events, event_kind):
    decisions = KIND_DECISIONS[event_kind]
    return next((event for event in reversed(events)
                 if event.get("kind") == "decision_picker"
                 and str(event.get("decision") or "").strip().lower()
                 in decisions), None)
