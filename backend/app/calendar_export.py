"""Turn a roadmap into an iCalendar (.ics) file the user can import into Google Calendar, Outlook or Apple Calendar.

Each phase gets a kick-off event, every milestone gets a target date spread evenly across its
phase, and the end of each phase gets a "time to update your CV" reminder with an alarm. A plan
that lives in someone's calendar gets followed; a PDF in a downloads folder doesn't.

Written by hand (RFC 5545) rather than pulling in a dependency: it's a small, well-defined format.
"""

import calendar
import hashlib
import re
from datetime import date, datetime, timedelta, timezone

from .schemas import Roadmap

PRODID = "-//No Strong Feelings//Career Roadmap//EN"


def add_months(d: date, months: int) -> date:
    """Same day-of-month `months` later, clamped to the end of shorter months (31 Jan + 1 month = 28/29 Feb)."""
    month_index = d.month - 1 + months
    year, month = d.year + month_index // 12, month_index % 12 + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def month_range(timeframe: str) -> tuple[int, int]:
    """'Months 4–6' -> (4, 6). Falls back to (1, 3) if the text isn't in the expected shape."""
    nums = [int(n) for n in re.findall(r"\d+", timeframe)]
    if len(nums) >= 2 and 1 <= nums[0] <= nums[1]:
        return nums[0], nums[1]
    if len(nums) == 1 and nums[0] >= 1:
        return nums[0], nums[0]
    return 1, 3


def escape(text: str) -> str:
    """Escape a value for an iCalendar TEXT property."""
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r\n", "\\n").replace("\n", "\\n")


def fold(line: str) -> str:
    """Fold a content line at 75 octets, as RFC 5545 requires (continuation lines start with a space)."""
    out, current = [], b""
    for ch in line:
        encoded = ch.encode("utf-8")
        limit = 75 if not out else 74  # continuation lines lose one octet to the leading space
        if len(current) + len(encoded) > limit:
            out.append(current.decode("utf-8"))
            current = b""
        current += encoded
    out.append(current.decode("utf-8"))
    return "\r\n ".join(out)


def _uid(*parts: str) -> str:
    digest = hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{digest}@no-strong-feelings"


def _event(uid: str, day: date, summary: str, description: str, stamp: str, alarm: bool = False) -> list[str]:
    lines = [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
        f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
        f"SUMMARY:{escape(summary)}",
        f"DESCRIPTION:{escape(description)}",
        "TRANSP:TRANSPARENT",
    ]
    if alarm:
        lines += ["BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{escape(summary)}", "TRIGGER:PT9H", "END:VALARM"]
    lines.append("END:VEVENT")
    return lines


def _milestone_text(m) -> str:
    bits = [f"{m.type}: {m.title}"]
    if m.provider:
        bits.append(f"by {m.provider}")
    if m.cost:
        bits.append(f"({m.cost})")
    text = " ".join(bits)
    if m.deliverable:
        text += f"\nDeliverable: {m.deliverable}"
    if m.url:
        text += f"\n{m.url}"
    return text


def roadmap_to_ics(roadmap: Roadmap, start: date | None = None) -> str:
    start = start or date.today()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = roadmap.summary.target_profile
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             f"X-WR-CALNAME:{escape(f'Roadmap: {target}')}"]  # fmt: skip

    for phase in roadmap.phases:
        first, last = month_range(phase.timeframe)
        phase_start = add_months(start, first - 1)
        phase_end = add_months(start, last) - timedelta(days=1)
        key = f"{target}|{phase.phase_number}"

        overview = "\n\n".join(_milestone_text(m) for m in phase.milestones)
        lines += _event(
            _uid(key, "start"),
            phase_start,
            f"Phase {phase.phase_number}: {phase.theme}",
            f"{phase.timeframe} of your plan to become a {target}.\n\nThis phase:\n\n{overview}",
            stamp,
        )

        # Spread milestone deadlines evenly so they don't all land on the last day of the phase.
        span = max((phase_end - phase_start).days, 1)
        count = len(phase.milestones)
        for i, m in enumerate(phase.milestones, start=1):
            due = phase_start + timedelta(days=round(span * i / (count + 1)))
            lines += _event(_uid(key, "m", str(i), m.title), due, f"Finish: {m.title}", _milestone_text(m), stamp)

        guide = phase.cv_injection_guide
        lines += _event(
            _uid(key, "cv"),
            phase_end,
            f"Update your CV ({guide.target_section})",
            f"Keywords to add: {', '.join(guide.keywords_to_add)}\n\n{guide.actionable_advice}",
            stamp,
            alarm=True,
        )

    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(line) for line in lines) + "\r\n"
