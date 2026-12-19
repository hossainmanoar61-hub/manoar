"""Shivam Enterprise - Mobile (Android) app.

Duti kaj:  1) Consumer Data Entry   2) Search / Edit / Delete
Ar upore "Import" button: computer-er courier_data.db phone-e ana.
"""
import calendar
import json
import os
import shutil
import traceback
from datetime import date, datetime

from kivy.animation import Animation
from kivy.app import App
from kivy.base import ExceptionHandler, ExceptionManager
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import (ListProperty, NumericProperty, ObjectProperty,
                             StringProperty)
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.recycleview import RecycleView
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import escape_markup, get_color_from_hex, platform

import store

# ---------------------------------------------------------------- colours
PRIMARY = get_color_from_hex("#0B3C5D")
HEADER_BG = get_color_from_hex("#243B6B")
NAV_BG = get_color_from_hex("#172554")
GOLD = get_color_from_hex("#E9C46A")
ACCENT = get_color_from_hex("#1E8E5A")
BG = get_color_from_hex("#F4F7F9")
TEXT = get_color_from_hex("#1F2937")
MUTED = get_color_from_hex("#60727B")
RED = get_color_from_hex("#C0392B")
GREY_BTN = get_color_from_hex("#E8EDF2")
URBAN_SEL = get_color_from_hex("#BBD7F2")
RURAL_SEL = get_color_from_hex("#BFE3CF")

KV = """
#:import Window kivy.core.window.Window
<FlatButton>:
    background_normal: ''
    background_down: ''
    background_disabled_normal: ''
    background_color: 0, 0, 0, 0
    color: 1, 1, 1, 1
    bold: True
    font_size: sp(15)
    size_hint_y: None
    height: dp(46)
    canvas.before:
        Color:
            rgba: self.bg if self.state == 'normal' else (self.bg[0] * 0.78, self.bg[1] * 0.78, self.bg[2] * 0.78, self.bg[3])
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(8)]

<Picker>:
    bg: 1, 1, 1, 1
    color: (0.12, 0.16, 0.22, 1) if self.value else (0.55, 0.6, 0.65, 1)
    bold: False
    font_size: sp(16)
    halign: 'left'
    valign: 'middle'
    text_size: self.width - dp(40), self.height
    padding_x: dp(12)
    canvas.after:
        Color:
            rgba: 0.75, 0.8, 0.85, 1
        Line:
            rounded_rectangle: [self.x, self.y, self.width, self.height, dp(8)]
            width: dp(1.1)
        Color:
            rgba: 0.14, 0.23, 0.42, 1
        Triangle:
            points: [self.right - dp(26), self.center_y + dp(3), self.right - dp(12), self.center_y + dp(3), self.right - dp(19), self.center_y - dp(5)]

<AppInput>:
    write_tab: False
    background_normal: ''
    background_active: ''
    background_disabled_normal: ''
    background_color: 1, 1, 1, 1
    foreground_color: 0.12, 0.16, 0.22, 1
    hint_text_color: 0.6, 0.65, 0.7, 1
    cursor_color: 0.14, 0.23, 0.42, 1
    font_size: sp(16)
    size_hint_y: None
    height: dp(46)
    padding: [dp(12), max(0, (self.height - self.line_height) / 2), dp(12), 0] if not self.multiline else [dp(12), dp(10), dp(12), dp(10)]
    canvas.after:
        Color:
            rgba: (0.14, 0.23, 0.42, 1) if self.focus else (0.75, 0.8, 0.85, 1)
        Line:
            rounded_rectangle: [self.x, self.y, self.width, self.height, dp(8)]
            width: dp(1.1)

<DateField>:
    orientation: 'horizontal'
    size_hint_y: None
    height: dp(46)
    spacing: dp(6)
    AppInput:
        id: inp
        hint_text: 'DD-MM-YYYY'
        multiline: False
    FlatButton:
        text: 'Today'
        size_hint_x: None
        width: dp(64)
        bg: 0.9, 0.93, 0.96, 1
        color: 0.12, 0.16, 0.22, 1
        on_release: root.set_text(root.today())
    FlatButton:
        text: 'Cal'
        size_hint_x: None
        width: dp(54)
        bg: 0.043, 0.235, 0.365, 1
        on_release: root.open_calendar()

<AreaTabs>:
    orientation: 'horizontal'
    size_hint_y: None
    height: dp(46)
    spacing: dp(8)
    FlatButton:
        text: 'URBAN'
        bg: root.urban_bg
        color: 0.12, 0.16, 0.22, 1
        on_release: root.value = 'Urban'
    FlatButton:
        text: 'RURAL'
        bg: root.rural_bg
        color: 0.12, 0.16, 0.22, 1
        on_release: root.value = 'Rural'

<Toast>:
    size_hint: None, None
    text_size: Window.width * 0.8, None
    halign: 'center'
    valign: 'middle'
    color: 1, 1, 1, 1
    font_size: sp(15)
    size: self.texture_size[0] + dp(36), self.texture_size[1] + dp(22)
    canvas.before:
        Color:
            rgba: self.bgc
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(20)]

<ResultCard>:
    orientation: 'vertical'
    size_hint_y: None
    padding: dp(12)
    spacing: dp(4)
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(10)]
        Color:
            rgba: 0.886, 0.91, 0.929, 1
        Line:
            rounded_rectangle: [self.x, self.y, self.width, self.height, dp(10)]
            width: 1
    Label:
        text: root.head
        markup: True
        bold: True
        color: 0.043, 0.235, 0.365, 1
        font_size: sp(17)
        size_hint_y: None
        height: dp(26)
        halign: 'left'
        valign: 'middle'
        shorten: True
        shorten_from: 'right'
        text_size: self.size
    Label:
        text: root.body
        markup: True
        color: 0.12, 0.16, 0.22, 1
        font_size: sp(14)
        halign: 'left'
        valign: 'top'
        text_size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(42)
        spacing: dp(8)
        FlatButton:
            text: 'Edit'
            height: dp(42)
            bg: 0.043, 0.235, 0.365, 1
            on_release: app.edit_record(root.rid)
        FlatButton:
            text: 'Delete'
            height: dp(42)
            bg: 0.753, 0.224, 0.169, 1
            on_release: app.confirm_delete(root.rid)

<ResultList>:
    viewclass: 'ResultCard'
    bar_width: dp(4)
    RecycleBoxLayout:
        default_size: None, None
        default_size_hint: 1, None
        size_hint_y: None
        height: self.minimum_height
        orientation: 'vertical'
        spacing: dp(8)
        padding: dp(10)
"""


# ---------------------------------------------------------------- widgets
class FlatButton(Button):
    bg = ListProperty([0.043, 0.235, 0.365, 1])


class AppInput(TextInput):
    pass


class Toast(Label):
    bgc = ListProperty([0.1, 0.1, 0.1, 0.92])


class Picker(FlatButton):
    """Dropdown-er bodole boro popup list (mobile-e dhorte shohoj)."""
    values = ListProperty([])
    value = StringProperty("")
    placeholder = StringProperty("Select")
    title = StringProperty("Select")
    on_select = ObjectProperty(None, allownone=True)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(value=self._upd, placeholder=self._upd)
        self._upd()

    def _upd(self, *a):
        self.text = self.value or self.placeholder

    def on_release(self):
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(6))
        sv = ScrollView(bar_width=dp(4))
        lst = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        lst.bind(minimum_height=lst.setter("height"))
        pop = Popup(title=self.title, content=box, size_hint=(0.92, 0.82))
        sel_btn = None
        for v in self.values:
            chosen = (v == self.value)
            b = FlatButton(text=v, bg=ACCENT if chosen else GREY_BTN,
                           color=(1, 1, 1, 1) if chosen else TEXT, bold=chosen)
            b.bind(on_release=lambda inst, val=v: self._choose(val, pop))
            lst.add_widget(b)
            if chosen:
                sel_btn = b
        sv.add_widget(lst)
        box.add_widget(sv)
        cancel = FlatButton(text="Cancel", bg=MUTED)
        cancel.bind(on_release=pop.dismiss)
        box.add_widget(cancel)
        pop.open()
        if sel_btn is not None:
            Clock.schedule_once(lambda dt: sv.scroll_to(sel_btn, padding=dp(60)), 0.15)

    def _choose(self, val, pop):
        self.value = val
        pop.dismiss()
        if self.on_select:
            self.on_select(val)


class AreaTabs(BoxLayout):
    value = StringProperty("Urban")
    urban_bg = ListProperty(URBAN_SEL)
    rural_bg = ListProperty(GREY_BTN)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(value=self._upd)
        self._upd()

    def _upd(self, *a):
        self.urban_bg = URBAN_SEL if self.value == "Urban" else GREY_BTN
        self.rural_bg = RURAL_SEL if self.value == "Rural" else GREY_BTN


class DateField(BoxLayout):
    def today(self):
        return store.today_ui()

    def get_text(self):
        return self.ids.inp.text

    def set_text(self, t):
        self.ids.inp.text = t or ""

    def open_calendar(self):
        iso = store.ui_to_iso(self.get_text())
        CalendarPopup(iso or None, self.set_text).open()


class CalendarPopup(Popup):
    def __init__(self, iso, on_pick, **kw):
        self._on_pick = on_pick
        try:
            d = datetime.strptime(iso, store.ISO_FMT).date() if iso else date.today()
        except ValueError:
            d = date.today()
        self.sel = d if iso else None
        self.year, self.month = d.year, d.month
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        nav = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
        for txt, dy, dm in (("<<", -1, 0), ("<", 0, -1)):
            b = FlatButton(text=txt, size_hint_x=None, width=dp(48), bg=PRIMARY)
            b.bind(on_release=lambda inst, dy=dy, dm=dm: self._move(dy, dm))
            nav.add_widget(b)
        self.lbl = Label(text="", bold=True, color=(1, 1, 1, 1), font_size=dp(16))
        nav.add_widget(self.lbl)
        for txt, dy, dm in ((">", 0, 1), (">>", 1, 0)):
            b = FlatButton(text=txt, size_hint_x=None, width=dp(48), bg=PRIMARY)
            b.bind(on_release=lambda inst, dy=dy, dm=dm: self._move(dy, dm))
            nav.add_widget(b)
        content.add_widget(nav)
        wk = GridLayout(cols=7, size_hint_y=None, height=dp(22))
        for n in ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"):
            wk.add_widget(Label(text=n, color=(0.78, 0.84, 0.9, 1), font_size=dp(13), bold=True))
        content.add_widget(wk)
        self.grid = GridLayout(cols=7, rows=6, spacing=dp(3), size_hint_y=None,
                               height=dp(6 * 40 + 5 * 3))
        content.add_widget(self.grid)
        close = FlatButton(text="Cancel", bg=MUTED)
        close.bind(on_release=lambda *a: self.dismiss())
        content.add_widget(close)
        super().__init__(title="Select Date", content=content,
                         size_hint=(0.95, None), height=dp(470), **kw)
        self._render()

    def _move(self, dy, dm):
        m = self.month + dm + 12 * dy
        y = self.year
        while m < 1:
            m += 12
            y -= 1
        while m > 12:
            m -= 12
            y += 1
        self.year, self.month = y, m
        self._render()

    def _render(self):
        self.lbl.text = f"{calendar.month_name[self.month]} {self.year}"
        self.grid.clear_widgets()
        weeks = calendar.Calendar(0).monthdayscalendar(self.year, self.month)
        while len(weeks) < 6:
            weeks.append([0] * 7)
        today = date.today()
        for wk in weeks:
            for day in wk:
                if day == 0:
                    self.grid.add_widget(Widget(size_hint_y=None, height=dp(40)))
                    continue
                is_sel = self.sel == date(self.year, self.month, day)
                is_today = today == date(self.year, self.month, day)
                bg = ACCENT if is_sel else (URBAN_SEL if is_today else GREY_BTN)
                b = FlatButton(text=str(day), height=dp(40), bg=bg,
                               color=(1, 1, 1, 1) if is_sel else TEXT)
                b.bind(on_release=lambda inst, dd=day: self._pick(dd))
                self.grid.add_widget(b)

    def _pick(self, day):
        self._on_pick(date(self.year, self.month, day).strftime(store.UI_DATE_FMT))
        self.dismiss()


# ---------------------------------------------------------------- the form
class RecordForm(BoxLayout):
    """Entry ar Edit - dui jaygay ekoi form. mode = 'entry' | 'edit'."""

    def __init__(self, app, mode="entry", **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        self.mode = mode
        self.rows = {}
        self._loading = False
        self._prev_doc = ""
        edit = mode == "edit"

        self.sv = ScrollView(bar_width=dp(4), scroll_type=["bars", "content"])
        self.col = BoxLayout(orientation="vertical", size_hint_y=None,
                             padding=[dp(14), dp(12), dp(14), dp(12)])
        self.col.bind(minimum_height=self.col.setter("height"))
        self.sv.add_widget(self.col)
        self.add_widget(self.sv)

        star = "" if edit else "  *"
        self.rep = Picker(values=store.REPRESENTATIVES, title="Representative",
                          value=store.REPRESENTATIVES[0])
        self.date = DateField()
        self.doc = Picker(values=store.DOCUMENT_TYPES, title="Documents Type",
                          placeholder="Select Documents Type", on_select=self._on_doc)
        self.name = AppInput(multiline=False)
        self.issue = AppInput(multiline=False)
        self.mobile = AppInput(multiline=False, input_type="tel")
        self.appno = AppInput(multiline=False)
        self.qty = AppInput(multiline=False, input_filter="int", input_type="number")
        self.status = Picker(values=store.RETURN_STATUS, title="Status", value="No")
        self.rdate = DateField()
        self.area = AreaTabs()
        self.month = Picker(values=store.MONTHS, title="Month",
                            value=store.MONTHS[date.today().month - 1])
        yr = date.today().year
        self.year = Picker(values=[str(y) for y in range(yr + 1, yr - 11, -1)],
                           title="Year", value=str(yr))
        self.orn = AppInput(multiline=False, input_filter="int", input_type="number")
        self.remarks = AppInput(multiline=True, height=dp(90))

        self._add("rep", "Representative" + star, self.rep)
        self._add("date", "Received Date (DD-MM-YYYY)" + star, self.date)
        self._add("doc", "Documents Type" + star, self.doc)
        self._add("name", "Consumer Name" + star, self.name)
        self._add("issue", "Issue No" + star, self.issue)
        self._add("mobile", "Mobile No" + star, self.mobile)
        self._add("appno", "Application No / Consumer ID", self.appno)
        self._add("qty", "Total Quantity" + star if not edit else "Quantity", self.qty)
        self._add("status", "Return Status", self.status)
        self._add("rdate", "Return Date (DD-MM-YYYY)", self.rdate)
        self._add("area", "Area" + star, self.area)
        self._add("month", "Month", self.month)
        self._add("year", "Year", self.year)
        self._add("orn", "Office Received No", self.orn)
        self._add("remarks", "Remarks", self.remarks)

        bar = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(8), spacing=dp(10))
        if edit:
            b1 = FlatButton(text="Cancel", bg=MUTED)
            b1.bind(on_release=lambda *a: app.show_tab("search"))
            b2 = FlatButton(text="Save Changes", bg=ACCENT)
            b2.bind(on_release=lambda *a: app.save_edit())
        else:
            b1 = FlatButton(text="Reset", bg=MUTED)
            b1.bind(on_release=lambda *a: self.reset())
            b2 = FlatButton(text="Save Entry", bg=ACCENT)
            b2.bind(on_release=lambda *a: app.save_entry())
        bar.add_widget(b1)
        bar.add_widget(b2)
        self.add_widget(bar)
        self.reset()

    # -- layout helpers
    def _add(self, key, label, widget):
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(3),
                        padding=[0, 0, 0, dp(10)])
        lab = Label(text=label, color=TEXT, bold=True, font_size=dp(13.5),
                    size_hint_y=None, height=dp(20), halign="left", valign="middle")
        lab.bind(size=lambda inst, s: setattr(inst, "text_size", (s[0], s[1])))
        box.add_widget(lab)
        box.add_widget(widget)
        box._full_h = dp(20) + dp(3) + widget.height + dp(10)
        box.height = box._full_h
        box._lab = lab
        self.rows[key] = box
        self.col.add_widget(box)

    def _show(self, key, flag):
        b = self.rows[key]
        if flag:
            b.height, b.opacity, b.disabled = b._full_h, 1, False
        else:
            b.height, b.opacity, b.disabled = 0, 0, True

    def _label(self, key, text):
        self.rows[key]._lab.text = text

    # -- behaviour
    def _on_doc(self, value):
        prev = self._prev_doc
        self._prev_doc = value
        if not self._loading:
            new_d, prev_d = store.is_delivery_doc(value), store.is_delivery_doc(prev)
            if self.mode == "entry":
                if new_d:
                    self.status.value = "Yes"
                elif prev_d:
                    self.status.value = "No"
            else:
                if new_d and not prev_d:
                    self.status.value = "Yes"
                elif prev_d and not new_d:
                    self.status.value = "No"
        self._apply()

    def _apply(self):
        doc = self.doc.value.strip()
        qty_doc = doc in store.QUANTITY_TYPES
        receipt = doc == store.RECEIPT_TYPE
        edit = self.mode == "edit"
        star = "" if edit else "  *"
        for k in ("name", "issue", "mobile", "appno"):
            self._show(k, edit or not qty_doc)
        self._show("qty", edit or qty_doc)
        self._label("qty", ("Total Quantity (0 or more)" if receipt else "Total Quantity") + star
                    if not edit else ("Quantity (0 or more)" if receipt else "Quantity"))
        self._show("rdate", not receipt)
        self._show("area", not receipt)
        self._show("month", receipt)
        self._show("year", receipt)
        delivery = store.is_delivery_doc(doc)
        self._label("status", "Delivery Status" if delivery else "Return Status")
        self.status.title = "Delivery Status" if delivery else "Return Status"
        self.status.values = ["Yes", "No"] if delivery else store.RETURN_STATUS
        if self.status.value not in ("Yes", "No"):
            self.status.value = "Yes" if delivery else "No"

    def reset(self):
        """Representative ar Area ager moto thake."""
        self._loading = True
        s = self.app.settings
        if self.mode == "entry":
            self.rep.value = s.get("last_rep") if s.get("last_rep") in store.REPRESENTATIVES \
                else store.REPRESENTATIVES[0]
            self.area.value = s.get("last_area") if s.get("last_area") in store.AREAS else "Urban"
        self.date.set_text(store.today_ui())
        self.doc.value = ""
        self._prev_doc = ""
        for w in (self.name, self.issue, self.mobile, self.appno, self.qty, self.orn, self.remarks):
            w.text = ""
        self.status.value = "No"
        self.rdate.set_text("")
        self.month.value = store.MONTHS[date.today().month - 1]
        self.year.value = str(date.today().year)
        self._loading = False
        self._apply()
        self.sv.scroll_y = 1

    def set_record(self, rec):
        self._loading = True
        doc = rec.get("documents_type") or ""
        orn, rest = store.split_office_received_no(rec.get("remarks"))
        self.rep.value = rec.get("representative") or store.REPRESENTATIVES[0]
        self.date.set_text(store.iso_to_ui(rec.get("received_date")))
        self.doc.value = doc
        self._prev_doc = doc
        self.name.text = rec.get("consumer_name") or ""
        self.issue.text = rec.get("issue_no") or ""
        self.mobile.text = rec.get("mobile_no") or ""
        self.appno.text = rec.get("application_no") or ""
        self.qty.text = str(store.qty_value(rec))
        self.area.value = (rec.get("area") or "Urban") if (rec.get("area") or "Urban") in store.AREAS else "Urban"
        self.rdate.set_text(store.iso_to_ui(rec.get("return_date")))
        self.month.value = rec.get("receipt_month") or store.MONTHS[date.today().month - 1]
        self.year.value = str(rec.get("receipt_year") or date.today().year)
        self.orn.text = orn
        self.remarks.text = rest
        self._loading = False
        self._apply()
        self.status.value = rec.get("return_status") or ("Yes" if store.is_delivery_doc(doc) else "No")
        self.sv.scroll_y = 1

    def get_data(self):
        """Valid data dict return kore, bhul hole ValueError(message)."""
        doc = self.doc.value.strip()
        if not doc:
            raise ValueError("Documents Type field is required.")
        qty_doc = doc in store.QUANTITY_TYPES
        receipt = doc == store.RECEIPT_TYPE
        edit = self.mode == "edit"
        name = self.name.text.strip()
        issue = self.issue.text.strip()
        mobile = self.mobile.text.strip()
        appno = self.appno.text.strip()
        qty = 1
        if qty_doc or edit:
            q = self.qty.text.strip()
            min_q = 0 if receipt else 1
            if not q.isdigit() or int(q) < min_q:
                raise ValueError("Total Quantity field is required (0 ba tar beshi)." if receipt
                                 else "Total Quantity field is required (kom-pokkhe 1).")
            qty = int(q)
        if not qty_doc and not edit:
            if not name:
                raise ValueError("Consumer Name field is required.")
            if not issue:
                raise ValueError("Issue No field is required.")
            if not mobile:
                raise ValueError("Mobile No field is required.")
        if edit and not qty_doc and not name:
            raise ValueError("Consumer Name field is required.")
        if not edit and qty_doc:
            name = issue = mobile = appno = ""
        recv = store.ui_to_iso(self.date.get_text())
        if not recv:
            raise ValueError("Received Date sothik DD-MM-YYYY format-e din (jemon 11-10-2026).")
        ret = "" if receipt else store.ui_to_iso(self.rdate.get_text())
        if ret is None:
            raise ValueError("Return Date sothik DD-MM-YYYY format-e din (jemon 11-10-2026).")
        return {
            "representative": self.rep.value,
            "received_date": recv,
            "consumer_name": name,
            "issue_no": issue,
            "application_no": appno,
            "documents_type": doc,
            "mobile_no": mobile,
            "return_status": self.status.value,
            "return_date": ret,
            "remarks": store.join_office_received_no(self.orn.text, self.remarks.text),
            "quantity": qty,
            "receipt_month": self.month.value if receipt else "",
            "receipt_year": self.year.value if receipt else "",
            "area": "" if receipt else self.area.value,
        }


# ---------------------------------------------------------------- results list
class ResultCard(RecycleDataViewBehavior, BoxLayout):
    rid = NumericProperty(0)
    head = StringProperty("")
    body = StringProperty("")


class ResultList(RecycleView):
    pass


def card_data(rec):
    esc = escape_markup
    doc = (rec.get("documents_type") or "").strip()
    receipt = doc == store.RECEIPT_TYPE
    name = (rec.get("consumer_name") or "").strip()
    head = esc(name) if name else esc(doc or "Entry")
    lines, est = [], 0

    def add(markup, plain):
        nonlocal est
        lines.append(markup)
        est += max(1, -(-len(plain) // 40))      # ~40 akkhor ek line-e

    d = store.iso_to_ui(rec.get("received_date"))
    if name:
        add(f"[color=#60727B]{d}[/color]   [b]{esc(doc)}[/b]", f"{d}   {doc}")
    else:
        add(f"[color=#60727B]{d}[/color]", d)
    qty = store.qty_value(rec)
    area = (rec.get("area") or "").strip()
    rep = rec.get("representative") or ""
    extra = f"   {area}" if area and not receipt else ""
    add(f"[color=#1B7F3B][b]{esc(rep)}[/b][/color]   Qty: {qty}{esc(extra)}", f"{rep}   Qty: {qty}{extra}")
    issue = (rec.get("issue_no") or "").strip()
    mobile = (rec.get("mobile_no") or "").strip()
    if issue or mobile:
        add(f"Issue: {esc(issue)}   Mobile: {esc(mobile)}", f"Issue: {issue}   Mobile: {mobile}")
    appno = (rec.get("application_no") or "").strip()
    if appno:
        add(f"App No / Consumer ID: {esc(appno)}", f"App No / Consumer ID: {appno}")
    st = rec.get("return_status") or ""
    rd = store.iso_to_ui(rec.get("return_date"))
    if receipt:
        bm = ((rec.get("receipt_month") or "") + " " + str(rec.get("receipt_year") or "")).strip()
        add(f"Delivery: {esc(st)}   Billing: {esc(bm)}", f"Delivery: {st}   Billing: {bm}")
    else:
        label = "Delivery" if store.is_delivery_doc(doc) else "Return"
        t = f"{label}: {st}" + (f"   Return Date: {rd}" if rd else "")
        add(esc(t), t)
    rem = (rec.get("remarks") or "").strip().replace("\n", " ")
    if rem:
        if len(rem) > 110:
            rem = rem[:107] + "..."
        add(f"[color=#60727B]Remarks: {esc(rem)}[/color]", "Remarks: " + rem)
    height = dp(17) * est + dp(26 + 42 + 24 + 12)
    return {"rid": rec["id"], "head": head, "body": "\n".join(lines), "height": height}


# ---------------------------------------------------------------- file picking
def pick_file(on_done, app):
    """on_done(path_or_None, error_or_None). Android-e system file picker, PC-te simple chooser."""
    if platform != "android":
        return _desktop_pick(on_done)
    from android import activity  # noqa
    from jnius import autoclass  # noqa
    Intent = autoclass("android.content.Intent")
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    REQ = 7421

    def on_result(request_code, result_code, intent):
        if request_code != REQ:
            return
        activity.unbind(on_activity_result=on_result)
        if result_code != -1 or intent is None:       # RESULT_OK = -1
            Clock.schedule_once(lambda dt: on_done(None, None))
            return
        uri = intent.getData()
        Clock.schedule_once(lambda dt: _copy_uri(uri, on_done, app))

    activity.bind(on_activity_result=on_result)
    it = Intent(Intent.ACTION_OPEN_DOCUMENT)
    it.addCategory(Intent.CATEGORY_OPENABLE)
    it.setType("*/*")
    PythonActivity.mActivity.startActivityForResult(it, REQ)


def _copy_uri(uri, on_done, app):
    try:
        from jnius import autoclass  # noqa
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        resolver = PythonActivity.mActivity.getContentResolver()
        pfd = resolver.openFileDescriptor(uri, "r")
        fd = pfd.detachFd()
        dest = os.path.join(app.cache_dir, "import_source.db")
        with os.fdopen(fd, "rb") as src, open(dest, "wb") as out:
            shutil.copyfileobj(src, out, 1024 * 1024)
        on_done(dest, None)
    except Exception as e:  # noqa
        on_done(None, f"File pora jayni: {e}")


def _desktop_pick(on_done):
    from kivy.uix.filechooser import FileChooserListView
    box = BoxLayout(orientation="vertical", spacing=dp(6))
    fc = FileChooserListView(path=os.path.expanduser("~"))
    box.add_widget(fc)
    row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
    pop = Popup(title="Select courier_data.db", content=box, size_hint=(0.95, 0.9))
    ok = FlatButton(text="Select", bg=ACCENT)
    cancel = FlatButton(text="Cancel", bg=MUTED)

    def _ok(*a):
        pop.dismiss()
        on_done(fc.selection[0] if fc.selection else None, None)
    ok.bind(on_release=_ok)
    cancel.bind(on_release=lambda *a: (pop.dismiss(), on_done(None, None)))
    row.add_widget(cancel)
    row.add_widget(ok)
    box.add_widget(row)
    pop.open()


# ---------------------------------------------------------------- the app
class ShivamApp(App):
    title = "Shivam Enterprise"

    # ---- setup
    def build(self):
        Builder.load_string(KV)
        Window.clearcolor = BG
        if platform == "android":
            Window.softinput_mode = "below_target"
        else:
            Window.size = (400, 780)
        self.data_dir = os.environ.get("SHIVAM_DATA_DIR") or self.user_data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.cache_dir = os.path.join(self.data_dir, "cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self.backup_dir = os.path.join(self.data_dir, "backups")
        self.settings_path = os.path.join(self.data_dir, "settings.json")
        self.settings = self._load_settings()
        store.init(os.path.join(self.data_dir, "courier_data.db"))
        self._edit_id = None
        self._busy = None

        root = FloatLayout()
        main = BoxLayout(orientation="vertical")

        header = BoxLayout(size_hint_y=None, height=dp(54), padding=[dp(14), dp(6), dp(8), dp(6)],
                           spacing=dp(8))
        with header.canvas.before:
            Color(*HEADER_BG)
            self._hbg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda w, v: setattr(self._hbg, "pos", v),
                    size=lambda w, v: setattr(self._hbg, "size", v))
        t = Label(text="SHIVAM ENTERPRISE", bold=True, color=GOLD, font_size=dp(18),
                  halign="left", valign="middle")
        t.bind(size=lambda i, s: setattr(i, "text_size", s))
        header.add_widget(t)
        imp = FlatButton(text="Import", size_hint_x=None, width=dp(86), height=dp(40),
                         bg=get_color_from_hex("#334E91"))
        imp.pos_hint = {"center_y": 0.5}
        imp.bind(on_release=lambda *a: self.import_dialog())
        header.add_widget(imp)
        main.add_widget(header)

        self.sm = ScreenManager(transition=NoTransition())
        # Entry
        s1 = Screen(name="entry")
        b1 = BoxLayout(orientation="vertical")
        b1.add_widget(self._title("Consumer Data Entry"))
        self.entry_form = RecordForm(self, "entry")
        b1.add_widget(self.entry_form)
        s1.add_widget(b1)
        self.sm.add_widget(s1)
        # Search
        self.sm.add_widget(self._build_search())
        # Edit
        s3 = Screen(name="edit")
        b3 = BoxLayout(orientation="vertical")
        self.edit_title = self._title("Edit Record")
        b3.add_widget(self.edit_title)
        self.edit_form = RecordForm(self, "edit")
        b3.add_widget(self.edit_form)
        s3.add_widget(b3)
        self.sm.add_widget(s3)
        main.add_widget(self.sm)

        tabs = BoxLayout(size_hint_y=None, height=dp(58))
        with tabs.canvas.before:
            Color(*NAV_BG)
            self._tbg = Rectangle(pos=tabs.pos, size=tabs.size)
        tabs.bind(pos=lambda w, v: setattr(self._tbg, "pos", v),
                  size=lambda w, v: setattr(self._tbg, "size", v))
        self.tab_btns = {}
        for key, label in (("entry", "Data Entry"), ("search", "Search / Edit / Delete")):
            b = FlatButton(text=label, height=dp(58), font_size=dp(15))
            b.bind(on_release=lambda inst, k=key: self.show_tab(k))
            self.tab_btns[key] = b
            tabs.add_widget(b)
        main.add_widget(tabs)

        root.add_widget(main)
        self.root_float = root
        self.show_tab("entry")
        Window.bind(on_keyboard=self._on_key)
        return root

    def _title(self, text):
        lab = Label(text=text, bold=True, color=PRIMARY, font_size=dp(18), size_hint_y=None,
                    height=dp(40), halign="left", valign="middle")
        lab.bind(size=lambda i, s: setattr(i, "text_size", (s[0] - dp(28), s[1])))
        lab.padding = (dp(14), 0)
        return lab

    def _build_search(self):
        scr = Screen(name="search")
        box = BoxLayout(orientation="vertical")
        box.add_widget(self._title("Search / Edit / Delete"))
        f = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8),
                      padding=[dp(12), 0, dp(12), dp(8)])
        f.bind(minimum_height=f.setter("height"))
        self.f_key = AppInput(multiline=False,
                              hint_text="Name / Mobile / Issue / App / Rcvd No")
        self.f_key.bind(on_text_validate=lambda *a: self.run_search())
        f.add_widget(self.f_key)
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        self.f_rep = Picker(values=["ALL"] + store.REPRESENTATIVES, title="Representative", value="ALL")
        self.f_doc = Picker(values=["ALL"] + store.DOCUMENT_TYPES, title="Documents Type", value="ALL")
        row.add_widget(self.f_rep)
        row.add_widget(self.f_doc)
        f.add_widget(row)
        row2 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        clr = FlatButton(text="Clear", bg=MUTED)
        clr.bind(on_release=lambda *a: self.clear_search())
        go = FlatButton(text="Search", bg=ACCENT)
        go.bind(on_release=lambda *a: self.run_search())
        row2.add_widget(clr)
        row2.add_widget(go)
        f.add_widget(row2)
        box.add_widget(f)
        self.result_info = Label(text="", color=PRIMARY, bold=True, size_hint_y=None,
                                 height=dp(26), font_size=dp(14))
        box.add_widget(self.result_info)
        self.results = ResultList()
        box.add_widget(self.results)
        scr.add_widget(box)
        return scr

    # ---- settings
    def _load_settings(self):
        try:
            with open(self.settings_path, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}

    def _save_settings(self):
        try:
            with open(self.settings_path, "w", encoding="utf-8") as fh:
                json.dump(self.settings, fh)
        except Exception:
            pass

    # ---- navigation / feedback
    def show_tab(self, key):
        self.sm.current = key
        active = "entry" if key == "entry" else "search"
        for k, b in self.tab_btns.items():
            on = (k == active)
            b.bg = list(HEADER_BG) if on else list(NAV_BG)
            b.color = GOLD if on else (0.72, 0.76, 0.85, 1)

    def toast(self, text, error=False):
        t = Toast(text=text)
        t.bgc = [0.75, 0.22, 0.17, 0.95] if error else [0.1, 0.1, 0.1, 0.92]
        t.pos_hint = {"center_x": 0.5, "y": 0.13}
        self.root_float.add_widget(t)
        anim = Animation(opacity=1, d=0.01) + Animation(opacity=1, d=1.6) + Animation(opacity=0, d=0.4)
        anim.bind(on_complete=lambda *a: self.root_float.remove_widget(t))
        anim.start(t)

    def alert(self, title, message, on_close=None):
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        lab = Label(text=message, color=(1, 1, 1, 1), halign="center", valign="middle",
                    font_size=dp(15))
        lab.bind(size=lambda i, s: setattr(i, "text_size", (s[0], None)))
        box.add_widget(lab)
        ok = FlatButton(text="OK", bg=ACCENT)
        box.add_widget(ok)
        pop = Popup(title=title, content=box, size_hint=(0.9, None), height=dp(260))
        ok.bind(on_release=lambda *a: (pop.dismiss(), on_close() if on_close else None))
        pop.open()

    def _on_key(self, window, key, *args):
        if key == 27 and self.sm.current == "edit":
            self.show_tab("search")
            return True
        return False

    # ---- entry
    def save_entry(self):
        f = self.entry_form
        try:
            data = f.get_data()
        except ValueError as e:
            self.alert("Validation Warning", str(e))
            return
        try:
            rid = store.add_record(data)
        except Exception as e:  # noqa
            self.alert("Error", f"Save hoyni: {e}")
            return
        self.settings["last_rep"] = data["representative"]
        if data["area"]:
            self.settings["last_area"] = data["area"]
        self._save_settings()
        f.reset()
        self.toast(f"Saved (ID #{rid})")

    # ---- search
    def clear_search(self):
        self.f_key.text = ""
        self.f_rep.value = "ALL"
        self.f_doc.value = "ALL"
        self.results.data = []
        self.result_info.text = ""

    def run_search(self):
        rep = "" if self.f_rep.value in ("", "ALL") else self.f_rep.value
        doc = "" if self.f_doc.value in ("", "ALL") else self.f_doc.value
        rows = store.search_records(self.f_key.text, rep, doc)
        self.results.data = [card_data(r) for r in rows]
        self.results.scroll_y = 1
        self.result_info.text = f"Total Matched Rows: {len(rows)}"

    def edit_record(self, rid):
        rec = store.get_record(int(rid))
        if not rec:
            self.toast("Record paoa jayni", error=True)
            return
        self._edit_id = rec["id"]
        self.edit_title.text = f"Edit Record #{rec['id']}"
        self.edit_form.set_record(rec)
        self.show_tab("edit")

    def save_edit(self):
        try:
            data = self.edit_form.get_data()
        except ValueError as e:
            self.alert("Validation Error", str(e))
            return
        try:
            store.update_record(self._edit_id, data)
        except Exception as e:  # noqa
            self.alert("Error", f"Update hoyni: {e}")
            return
        self.show_tab("search")
        self.run_search()
        self.toast("Updated")

    def confirm_delete(self, rid):
        rec = store.get_record(int(rid))
        if not rec:
            return
        who = rec.get("consumer_name") or rec.get("documents_type") or ""
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        lab = Label(text=f"Are you sure you want to delete this record permanently?\n\n"
                         f"#{rec['id']}  {who}\n{store.iso_to_ui(rec.get('received_date'))}",
                    color=(1, 1, 1, 1), halign="center", valign="middle", font_size=dp(15))
        lab.bind(size=lambda i, s: setattr(i, "text_size", (s[0], None)))
        box.add_widget(lab)
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(10))
        no = FlatButton(text="Cancel", bg=MUTED)
        yes = FlatButton(text="Delete", bg=RED)
        row.add_widget(no)
        row.add_widget(yes)
        box.add_widget(row)
        pop = Popup(title="Confirm Deletion", content=box, size_hint=(0.9, None), height=dp(300))
        no.bind(on_release=pop.dismiss)

        def _do(*a):
            pop.dismiss()
            store.delete_record(rec["id"])
            self.run_search()
            self.toast("Deleted")
        yes.bind(on_release=_do)
        pop.open()

    # ---- import from computer
    def import_dialog(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        lab = Label(text="Computer-er purono data phone-e anar jonno:\n\n"
                         "1. Computer-er software folder theke  courier_data.db  file-ta "
                         "phone-e pathan (USB / WhatsApp / Google Drive diye).\n"
                         "2. Niche 'Select File' chepe oi file-ta select korun.",
                    color=(1, 1, 1, 1), halign="left", valign="top", font_size=dp(14.5))
        lab.bind(size=lambda i, s: setattr(i, "text_size", (s[0], s[1])))
        box.add_widget(lab)
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(10))
        c = FlatButton(text="Cancel", bg=MUTED)
        s = FlatButton(text="Select File", bg=ACCENT)
        row.add_widget(c)
        row.add_widget(s)
        box.add_widget(row)
        pop = Popup(title="Import Data from Computer", content=box, size_hint=(0.92, None),
                    height=dp(310))
        c.bind(on_release=pop.dismiss)
        s.bind(on_release=lambda *a: (pop.dismiss(), pick_file(self._after_pick, self)))
        pop.open()

    def _after_pick(self, path, err):
        if err:
            self.alert("Import Error", err)
            return
        if not path:
            return
        try:
            rows = store._read_source(path)
        except store.ImportError_ as e:
            self.alert("Import Error", str(e))
            return
        except Exception as e:  # noqa
            self.alert("Import Error", f"File pora jayni: {e}")
            return
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        lab = Label(text=f"File-e {len(rows)} ti record ache.\nPhone-e ekhon {store.count_records()} ti record ache.\n\n"
                         "[b]Add New Only[/b]: shudhu notun record jog hobe, age-r data thakbe "
                         "(ek-i file duibar dilew duplicate hobe na).\n\n"
                         "[b]Replace All[/b]: phone-er sob record muche computer-er data boshbe.",
                    markup=True, color=(1, 1, 1, 1), halign="left", valign="top", font_size=dp(14.5))
        lab.bind(size=lambda i, s: setattr(i, "text_size", (s[0], s[1])))
        box.add_widget(lab)
        b_merge = FlatButton(text="Add New Only", bg=ACCENT)
        b_rep = FlatButton(text="Replace All", bg=RED)
        b_cancel = FlatButton(text="Cancel", bg=MUTED)
        for b in (b_merge, b_rep, b_cancel):
            box.add_widget(b)
        pop = Popup(title="Import Mode", content=box, size_hint=(0.92, None), height=dp(470))
        b_cancel.bind(on_release=pop.dismiss)
        b_merge.bind(on_release=lambda *a: (pop.dismiss(), self._run_import(path, "merge")))
        b_rep.bind(on_release=lambda *a: (pop.dismiss(), self._run_import(path, "replace")))
        pop.open()

    def _run_import(self, path, mode):
        busy = Popup(title="Importing...", content=Label(text="Please wait..."),
                     size_hint=(0.7, None), height=dp(140), auto_dismiss=False)
        busy.open()

        def _go(dt):
            try:
                res = store.import_db(path, mode, self.backup_dir)
            except Exception as e:  # noqa
                busy.dismiss()
                self.alert("Import Error", f"Import hoyni:\n{e}")
                return
            busy.dismiss()
            self.alert("Import Complete",
                       f"Notun jog hoyeche: {res['added']}\nAge-i chhilo (skip): {res['skipped']}\n"
                       f"File-e mot: {res['total_in_file']}")
        Clock.schedule_once(_go, 0.3)


class CrashLogger(ExceptionHandler):
    def handle_exception(self, inst):
        try:
            d = os.environ.get("SHIVAM_DATA_DIR") or App.get_running_app().user_data_dir
            with open(os.path.join(d, "error_log.txt"), "a", encoding="utf-8") as fh:
                fh.write(datetime.now().strftime("[%Y-%m-%d %H:%M:%S]\n") +
                         "".join(traceback.format_exception(type(inst), inst, inst.__traceback__)) + "\n")
            app = App.get_running_app()
            if app:
                Clock.schedule_once(lambda dt: app.toast("Ekta shomossha hoyeche (error_log.txt)", error=True))
        except Exception:
            pass
        return ExceptionManager.PASS


ExceptionManager.add_handler(CrashLogger())

if __name__ == "__main__":
    ShivamApp().run()
