"""
gui.windows_today
===================

The Today window of MIA's Windows app (docs/mia_os/MIA_WINDOWS_APP_PLAN.md W2): the same card as MIA OS's Today card
on the desktop (core/desktop_today.py: her greeting, the date, the weather, what needs him and the first few, what's
next, the greenhouse in one line), in a small window above the tray, like Windows' own flyouts.

- Opened from her tray icon's menu ("Today"), and once at a sign-in start when something needs him (gui/windows_tray.py),
  then hiding by itself after `SIGN_IN_SHOWN_MS` unless he's pointing at it.
- A click on it opens her window on Home; it hides when he clicks elsewhere, or with Esc.
- `lines(card)` (what it says) and `place(...)` (where: the bottom-right corner of the screen's work area, above the
  taskbar, with a margin) are pure and tested; Qt is imported only when the window is made.

It only reads: nothing here changes a record.
"""

from __future__ import annotations

from core.logger import get_logger

log = get_logger(__name__)

WIDTH = 360
MARGIN = 12
SIGN_IN_SHOWN_MS = 30_000


def lines(card: dict) -> list[tuple[str, str]]:
    """Pure logic. What the Today window says, as (kind, text) rows: the greeting ("title"), the date and weather
    ("quiet"), how many things need him or that nothing does ("line"), up to the card's first few ("item"), and
    what's next and the greenhouse ("quiet"); a part the card hasn't got is left out."""
    card = card or {}
    rows = [("title", card.get("greeting") or "MIA")]
    when = " · ".join(part for part in (card.get("date"), card.get("weather")) if part)
    if when:
        rows.append(("quiet", when))
    needs = int(card.get("needs") or 0)
    rows.append(("line", "Nothing needs you right now." if needs <= 0 else
                 "1 thing needs you" if needs == 1 else f"{needs} things need you"))
    rows += [("item", f"• {title}") for title in (card.get("due") or [])]
    if card.get("next"):
        rows.append(("quiet", f"Next: {card['next']}"))
    if card.get("status"):
        rows.append(("quiet", card["status"]))
    return rows


def place(area_x: int, area_y: int, area_w: int, area_h: int, height: int, width: int = WIDTH) -> tuple:
    """Pure logic. The window's (x, y, width, height): the bottom-right of the screen's work area (the part the
    taskbar doesn't cover, wherever the taskbar is), a margin in, never wider or taller than that area."""
    width = min(width, max(160, area_w - 2 * MARGIN))
    height = min(height, max(120, area_h - 2 * MARGIN))
    return (area_x + area_w - width - MARGIN, area_y + area_h - height - MARGIN, width, height)


def make_window(context, open_home):
    """The Today window (a QWidget): frameless, on top, not in the taskbar. `open_home()` is called on a click.
    Made here so Qt is imported only when it's wanted."""
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtWidgets import QApplication, QFrame, QLabel, QVBoxLayout

    class TodayWindow(QFrame):
        """Her Today card in a small window above the tray."""

        def __init__(self) -> None:
            """An empty card; show_card() fills it."""
            super().__init__(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
                             | Qt.WindowType.WindowStaysOnTopHint)
            self.setObjectName("TodayWindow")
            self.setFrameShape(QFrame.Shape.StyledPanel)
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.setToolTip("Open MIA")
            self._layout = QVBoxLayout(self)
            self._layout.setContentsMargins(16, 14, 16, 14)
            self._layout.setSpacing(4)
            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.timeout.connect(self._hide_unless_pointed_at)

        def show_card(self, for_ms: int = 0) -> None:
            """Reads the card now (core/desktop_today.today) and shows it in the corner; with `for_ms`, hides itself
            after that long unless the pointer is on it."""
            from core import desktop_today

            try:
                card = desktop_today.today(context)
            except Exception:  # noqa: BLE001 (a card that can't be read says so rather than failing)
                log.exception("Couldn't read the Today card.")
                card = {"greeting": "MIA", "needs": 0}
            while self._layout.count():
                item = self._layout.takeAt(0)
                if item.widget() is not None:
                    item.widget().deleteLater()
            for kind, text in lines(card):
                label = QLabel(text)
                label.setWordWrap(True)
                label.setObjectName({"title": "TodayTitle", "quiet": "TodayQuiet"}.get(kind, "TodayLine"))
                if kind == "title":
                    font = label.font()
                    font.setPointSizeF(font.pointSizeF() * 1.35)
                    font.setBold(True)
                    label.setFont(font)
                elif kind == "quiet":
                    label.setEnabled(False)  # the theme's quieter text
                self._layout.addWidget(label)
            screen = QApplication.screenAt(self.cursor().pos()) or QApplication.primaryScreen()
            area = screen.availableGeometry()
            self.setFixedWidth(min(WIDTH, area.width() - 2 * MARGIN))
            self.adjustSize()
            x, y, width, height = place(area.x(), area.y(), area.width(), area.height(), self.sizeHint().height())
            self.setGeometry(x, y, width, height)
            self.show()
            self.raise_()
            if for_ms:
                self._timer.start(for_ms)
            else:
                self._timer.stop()
                self.activateWindow()

        def _hide_unless_pointed_at(self) -> None:
            """The sign-in showing's time is up: hides, unless he's pointing at it (then checks again shortly)."""
            if self.underMouse():
                self._timer.start(5_000)
            else:
                self.hide()

        def mouseReleaseEvent(self, event) -> None:  # noqa: N802 (Qt's name)
            """A click opens her window on Home and hides the card."""
            self.hide()
            open_home()

        def keyPressEvent(self, event) -> None:  # noqa: N802 (Qt's name)
            """Esc hides the card."""
            if event.key() == Qt.Key.Key_Escape:
                self.hide()
            else:
                super().keyPressEvent(event)

        def changeEvent(self, event) -> None:  # noqa: N802 (Qt's name)
            """Clicking anywhere else (the card no longer the active window) hides it, like a Windows flyout."""
            from PySide6.QtCore import QEvent

            super().changeEvent(event)
            if event.type() == QEvent.Type.ActivationChange and not self.isActiveWindow() and not self._timer.isActive():
                self.hide()

    return TodayWindow()
