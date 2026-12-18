"""GNOME (Adwaita) theme for the WinISO GUI.

The palette, rounded controls and typography follow the Adwaita light style and
the GNOME Human Interface Guidelines, so the window matches a native GNOME
desktop application. The system UI font (Cantarell on GNOME) is used whenever
it is available.
"""

import os

import wx

# --------------------------------------------------------------------------
# Palette (Adwaita light)
# --------------------------------------------------------------------------
BG = wx.Colour(0xFA, 0xFA, 0xFA)          # window background
HEADER = wx.Colour(0xEB, 0xEB, 0xEB)      # header bar
SURFACE = wx.Colour(0xFF, 0xFF, 0xFF)     # cards, views, entries
SURFACE_ALT = wx.Colour(0xF2, 0xF2, 0xF2) # hover states, subtle fills
BORDER = wx.Colour(0xDE, 0xDD, 0xDA)      # 1px hairlines
BORDER_STRONG = wx.Colour(0xC0, 0xBF, 0xBC)

TEXT = wx.Colour(0x2E, 0x34, 0x36)
MUTED = wx.Colour(0x5E, 0x5C, 0x64)
DIM = wx.Colour(0x9A, 0x99, 0x96)

ACCENT = wx.Colour(0x35, 0x84, 0xE4)      # Adwaita blue 3
ACCENT_HOVER = wx.Colour(0x1C, 0x71, 0xD8)
ACCENT_SOFT = wx.Colour(0xD7, 0xE8, 0xFB)
SUCCESS = wx.Colour(0x26, 0xA2, 0x69)
WARNING = wx.Colour(0xE5, 0xA5, 0x0A)
DANGER = wx.Colour(0xC0, 0x1C, 0x28)

FONTS = {"title": None, "heading": None, "label": None, "body": None, "small": None}

_UI_FACES = ("Cantarell", "Adwaita Sans", "Inter", "Noto Sans", "Ubuntu",
             "DejaVu Sans", "Segoe UI")


def register_fonts(data_directory=None):
    """Build the interface fonts from the GNOME/system UI face."""
    def resolve_face():
        for face in _UI_FACES:
            probe = wx.Font(wx.FontInfo(11).FaceName(face))
            if probe.GetFaceName() == face:
                return face
        return ""

    face = resolve_face()

    def build(size, weight=wx.FONTWEIGHT_NORMAL):
        font = wx.Font(wx.FontInfo(size))
        if face:
            font.SetFaceName(face)
        font.SetWeight(weight)
        return font

    FONTS["title"] = build(15, wx.FONTWEIGHT_BOLD)
    FONTS["heading"] = build(11, wx.FONTWEIGHT_BOLD)
    FONTS["label"] = build(11)
    FONTS["body"] = build(11)
    FONTS["small"] = build(10)
    return FONTS


def ui_font(kind, fallback_widget=None):
    """Return one of the registered fonts, falling back to the widget font."""
    font = FONTS.get(kind)
    if font is not None:
        return wx.Font(font)
    return wx.Font(fallback_widget.GetFont()) if fallback_widget is not None else wx.Font(wx.FontInfo(11))


# --------------------------------------------------------------------------
# Surfaces
# --------------------------------------------------------------------------
class HeaderBar(wx.Panel):
    """GNOME-style header bar: light grey strip with a bottom hairline."""

    def __init__(self, parent, id=wx.ID_ANY, **kwargs):
        super(HeaderBar, self).__init__(parent, id, **kwargs)
        self.SetBackgroundColour(HEADER)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.SetMinSize((-1, 52))
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_SIZE, lambda event: (self.Refresh(), event.Skip()))

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(HEADER))
        dc.Clear()
        width, height = self.GetClientSize()
        dc.SetPen(wx.Pen(BORDER, 1))
        dc.DrawLine(0, height - 1, width, height - 1)


class AppSurface(wx.Panel):
    """Plain application background."""

    def __init__(self, parent, id=wx.ID_ANY, **kwargs):
        super(AppSurface, self).__init__(parent, id, **kwargs)
        self.SetBackgroundColour(BG)


class Card(wx.Panel):
    """White rounded card (libadwaita boxed list) with a 1px border."""

    def __init__(self, parent, id=wx.ID_ANY, accent=ACCENT, **kwargs):
        super(Card, self).__init__(parent, id, **kwargs)
        self.accent = accent
        self.SetBackgroundColour(SURFACE)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_SIZE, lambda event: (self.Refresh(), event.Skip()))

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(BG))
        dc.Clear()
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        width, height = self.GetClientSize()
        gc.SetBrush(wx.Brush(SURFACE))
        gc.SetPen(wx.Pen(BORDER, 1))
        gc.DrawRoundedRectangle(0.5, 0.5, width - 1, height - 1, 12)


# --------------------------------------------------------------------------
# Controls
# --------------------------------------------------------------------------
class FieldFrame(wx.Panel):
    """Rounded 1px border around an entry, like a libadwaita text field."""

    def __init__(self, parent, id=wx.ID_ANY, accent=BORDER, background=SURFACE, min_height=34):
        super(FieldFrame, self).__init__(parent, id)
        self.accent = accent
        self.background = background
        self.SetMinSize((-1, min_height))
        self.SetBackgroundColour(background)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_SIZE, lambda event: (self.Refresh(), event.Skip()))

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(self.background))
        dc.Clear()
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        width, height = self.GetClientSize()
        gc.SetBrush(wx.Brush(SURFACE))
        gc.SetPen(wx.Pen(BORDER_STRONG if self.IsEnabled() else BORDER, 1))
        gc.DrawRoundedRectangle(0.5, 0.5, width - 1, height - 1, 8)


class FlatButton(wx.Control):
    """Adwaita button: filled = suggested action, outlined = normal button."""

    def __init__(self, parent, id=wx.ID_ANY, label="", accent=ACCENT, filled=False,
                 min_size=(120, 34), background=SURFACE):
        super(FlatButton, self).__init__(parent, id, size=min_size, style=wx.BORDER_NONE)
        self.label = label
        self.accent = accent
        self.filled = filled
        self.background = background
        self.hover = False
        self.SetMinSize(min_size)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_ERASE_BACKGROUND, lambda event: None)
        self.Bind(wx.EVT_ENTER_WINDOW, self.on_enter)
        self.Bind(wx.EVT_LEAVE_WINDOW, self.on_leave)
        self.Bind(wx.EVT_LEFT_DOWN, lambda event: self.SetFocus())
        self.Bind(wx.EVT_LEFT_UP, self.on_click)
        self.Bind(wx.EVT_KEY_UP, self.on_key)

    def on_enter(self, event):
        self.hover = True
        self.SetCursor(wx.Cursor(wx.CURSOR_HAND))
        self.Refresh()

    def on_leave(self, event):
        self.hover = False
        self.Refresh()

    def on_key(self, event):
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_SPACE):
            self.on_click(event)
        else:
            event.Skip()

    def on_click(self, __):
        if not self.IsEnabled():
            return
        event = wx.CommandEvent(wx.EVT_BUTTON.typeId, self.GetId())
        event.SetEventObject(self)
        self.GetEventHandler().ProcessEvent(event)

    def SetLabel(self, label):
        self.label = label
        self.Refresh()

    def GetLabel(self):
        return self.label

    def Enable(self, enable=True):
        super(FlatButton, self).Enable(enable)
        self.Refresh()

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(self.background))
        dc.Clear()
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        width, height = self.GetClientSize()
        enabled = self.IsEnabled()
        radius = 8

        if not enabled:
            fill, border, text = SURFACE_ALT, BORDER, DIM
        elif self.filled:
            fill = ACCENT_HOVER if self.hover else ACCENT
            border, text = fill, wx.WHITE
        else:
            fill = SURFACE_ALT if self.hover else SURFACE
            border, text = BORDER_STRONG, TEXT

        gc.SetBrush(wx.Brush(fill))
        gc.SetPen(wx.Pen(border, 1))
        gc.DrawRoundedRectangle(0.5, 0.5, width - 1, height - 1, radius)

        font = ui_font("label", self)
        font.SetWeight(wx.FONTWEIGHT_BOLD if self.filled else wx.FONTWEIGHT_NORMAL)
        gc.SetFont(font, text)
        text_width, text_height = gc.GetTextExtent(self.label)
        gc.DrawText(self.label, (width - text_width) / 2, (height - text_height) / 2)


class RadioOption(wx.Control):
    """Adwaita radio button (mutual exclusion handled by the owner)."""

    def __init__(self, parent, id=wx.ID_ANY, label="", accent=ACCENT, background=SURFACE):
        super(RadioOption, self).__init__(parent, id, size=(-1, 26), style=wx.BORDER_NONE)
        self.label = label
        self.accent = accent
        self.background = background
        self.selected = False
        self.hover = False
        self.SetMinSize((-1, 26))
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_ERASE_BACKGROUND, lambda event: None)
        self.Bind(wx.EVT_ENTER_WINDOW, lambda event: (setattr(self, "hover", True),
                                                      self.SetCursor(wx.Cursor(wx.CURSOR_HAND)),
                                                      self.Refresh()))
        self.Bind(wx.EVT_LEAVE_WINDOW, lambda event: (setattr(self, "hover", False), self.Refresh()))
        self.Bind(wx.EVT_LEFT_UP, self.on_click)
        self.Bind(wx.EVT_KEY_UP, self.on_key)

    def on_click(self, __):
        if self.IsEnabled() and not self.selected:
            self.SetValue(True)
            event = wx.CommandEvent(wx.EVT_RADIOBUTTON.typeId, self.GetId())
            event.SetEventObject(self)
            self.GetEventHandler().ProcessEvent(event)

    def on_key(self, event):
        if event.GetKeyCode() in (wx.WXK_RETURN, wx.WXK_SPACE):
            self.on_click(event)
        else:
            event.Skip()

    def SetValue(self, value):
        self.selected = bool(value)
        self.Refresh()

    def GetValue(self):
        return self.selected

    def Enable(self, enable=True):
        super(RadioOption, self).Enable(enable)
        self.Refresh()

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(self.background))
        dc.Clear()
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        height = self.GetClientSize().height
        centre_y = height / 2.0
        enabled = self.IsEnabled()
        radius = 8

        gc.SetBrush(wx.Brush(SURFACE))
        gc.SetPen(wx.Pen(ACCENT if self.selected and enabled else BORDER_STRONG, 1))
        gc.DrawEllipse(4, centre_y - radius, radius * 2, radius * 2)

        if self.selected:
            gc.SetBrush(wx.Brush(ACCENT if enabled else DIM))
            gc.SetPen(wx.TRANSPARENT_PEN)
            gc.DrawEllipse(8, centre_y - radius + 4, (radius - 4) * 2, (radius - 4) * 2)

        gc.SetFont(ui_font("body", self), TEXT if enabled else DIM)
        text_width, text_height = gc.GetTextExtent(self.label)
        gc.DrawText(self.label, 30, centre_y - text_height / 2.0)


class ProgressBar(wx.Control):
    """Thin Adwaita progress bar with an indeterminate sweep."""

    def __init__(self, parent, id=wx.ID_ANY, accent=ACCENT, background=SURFACE):
        super(ProgressBar, self).__init__(parent, id, size=(-1, 8), style=wx.BORDER_NONE)
        self.value = 0
        self.pulse_position = 0
        self.idle = True
        self.accent = accent
        self.background = background
        self.SetMinSize((-1, 8))
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.Bind(wx.EVT_PAINT, self.on_paint)
        self.Bind(wx.EVT_ERASE_BACKGROUND, lambda event: None)

    def SetValue(self, value):
        self.value = max(0, min(100, int(value)))
        self.idle = self.value == 0
        self.Refresh()

    def Pulse(self):
        self.pulse_position = (self.pulse_position + 7) % 140
        self.idle = False
        self.Refresh()

    def on_paint(self, __=None):
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(self.background))
        dc.Clear()
        gc = wx.GraphicsContext.Create(dc)
        if gc is None:
            return

        width, height = self.GetClientSize()
        radius = height / 2.0

        gc.SetPen(wx.TRANSPARENT_PEN)
        gc.SetBrush(wx.Brush(BORDER))
        gc.DrawRoundedRectangle(0, 0, width, height, radius)

        if self.value > 0:
            filled = max(height, width * self.value / 100.0)
            gc.SetBrush(wx.Brush(ACCENT))
            gc.DrawRoundedRectangle(0, 0, filled, height, radius)
        elif not self.idle:
            sweep = width / 3.0
            x = (width + sweep) * self.pulse_position / 140.0 - sweep
            gc.SetBrush(wx.Brush(ACCENT_SOFT))
            gc.DrawRoundedRectangle(max(0, x), 0, min(sweep, width - max(0, x)), height, radius)


# --------------------------------------------------------------------------
# Installation progress dialog
# --------------------------------------------------------------------------
class InstallProgressDialog(wx.Dialog):
    """Modal progress dialog used by the CLI-style flows."""

    def __init__(self, parent, title, message, maximum=101):
        style = wx.DEFAULT_DIALOG_STYLE & ~wx.CLOSE_BOX & ~wx.MAXIMIZE_BOX
        super(InstallProgressDialog, self).__init__(parent, wx.ID_ANY, title, style=style)
        self.SetBackgroundColour(SURFACE)
        self.maximum = maximum
        self.cancelled = False

        sizer = wx.BoxSizer(wx.VERTICAL)

        self.title_label = wx.StaticText(self, wx.ID_ANY, title)
        self.title_label.SetFont(ui_font("title", self))
        self.title_label.SetForegroundColour(TEXT)
        sizer.Add(self.title_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 20)

        self.status_label = wx.StaticText(self, wx.ID_ANY, message)
        self.status_label.SetFont(ui_font("body", self))
        self.status_label.SetForegroundColour(MUTED)
        sizer.Add(self.status_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 20)

        self.progress = ProgressBar(self, background=SURFACE)
        sizer.Add(self.progress, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 20)

        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        button_sizer.AddStretchSpacer(1)
        self.cancel_button = FlatButton(self, label="Cancel", min_size=(100, 32), background=SURFACE)
        button_sizer.Add(self.cancel_button, 0, wx.ALL, 20)
        sizer.Add(button_sizer, 0, wx.EXPAND)

        self.SetSizer(sizer)
        self.SetClientSize((520, 200))

        self.cancel_button.Bind(wx.EVT_BUTTON, self.on_cancel)
        self.Bind(wx.EVT_CLOSE, self.on_close)

        self.CentreOnParent()

    def on_cancel(self, __):
        self.cancelled = True
        self.status_label.SetLabel("Cancelling...")
        self.Layout()

    def on_close(self, __):
        self.cancelled = True

    def Show(self, show=True):
        if show:
            super(InstallProgressDialog, self).Show()
            wx.Yield()
            return True
        return super(InstallProgressDialog, self).Show(show)

    def Pulse(self, message=None):
        if message is not None:
            self.status_label.SetLabel(str(message))
        self.progress.Pulse()
        wx.Yield()
        return (not self.cancelled,)

    def Update(self, value, message=None):
        if message is not None:
            self.status_label.SetLabel(str(message))
        self.progress.SetValue(min(100, int(value * 100 / max(1, self.maximum - 1))))
        wx.Yield()
        return (not self.cancelled,)

    def Resume(self):
        """Undo a cancel request when the user chooses to keep installing."""
        self.cancelled = False
        return True
