#!/usr/bin/env python3
"""
DCA Tracker - Registro de aportaciones periódicas (Dollar Cost Averaging)
v2.6. PyQt6 + Almacenamiento aislado en la carpeta de datos del sistema.
"""

import sys
import os
import csv
import json
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QDialog, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QLineEdit, QDoubleSpinBox, QSpinBox,
    QScrollArea, QFrame, QTextEdit, QCheckBox, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QStackedWidget, QComboBox, QProgressBar,
    QListWidget, QListWidgetItem, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

# ----------------------------------------------------------------------
# Rutas y persistencia (Estándar profesional por sistema operativo)
# ----------------------------------------------------------------------

if sys.platform == "win32":
    DATA_DIR = Path(os.getenv("APPDATA", "")) / "DCATracker"
elif sys.platform == "darwin":
    DATA_DIR = Path.home() / "Library" / "Application Support" / "DCATracker"
else:
    # Linux / BSD (Estándar XDG)
    DATA_DIR = Path.home() / ".local" / "share" / "dca_tracker"

# Crear la carpeta del sistema si aún no existe
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATA_FILE = str(DATA_DIR / "dca_data.json")
UP_ARROW_PATH = str(DATA_DIR / "up_arrow.svg").replace("\\", "/")
DOWN_ARROW_PATH = str(DATA_DIR / "down_arrow.svg").replace("\\", "/")
CHECK_PATH = str(DATA_DIR / "check.svg").replace("\\", "/")

MESES_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
            "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

def ensure_svg_assets():
    svgs = {
        UP_ARROW_PATH: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="18 15 12 9 6 15"></polyline></svg>',
        DOWN_ARROW_PATH: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>',
        CHECK_PATH: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>'
    }
    for path, content in svgs.items():
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

ensure_svg_assets()

# ----------------------------------------------------------------------
# Sistema de temas
# ----------------------------------------------------------------------

THEMES = {
    "navy": {
        "name": "Navy Azul", "bg": "#0a1420", "panel": "#101f30", "panel_border": "#1b3149",
        "field_bg": "#0d1b29", "field_border": "#274058", "text": "#e6f0fa",
        "text_dim": "#7b93ac", "text_faint": "#5b7590", "accent": "#38bdf8",
        "accent_strong": "#1d4ed8", "accent_strong_hover": "#2563eb", "success": "#4ade80",
        "warning": "#fbbf24", "danger_bg": "#3f1414", "danger_text": "#f87171", "danger_bg_hover": "#5c1c1c",
    },
    "slate": {
        "name": "Gris Pizarra", "bg": "#16181d", "panel": "#202329", "panel_border": "#31353e",
        "field_bg": "#1b1e24", "field_border": "#383c46", "text": "#eceef1",
        "text_dim": "#9aa1ad", "text_faint": "#6f7583", "accent": "#5eead4",
        "accent_strong": "#0d9488", "accent_strong_hover": "#14b8a6", "success": "#86efac",
        "warning": "#fcd34d", "danger_bg": "#3a1f1f", "danger_text": "#fca5a5", "danger_bg_hover": "#4d2828",
    },
    "plum": {
        "name": "Ciruela", "bg": "#160f1e", "panel": "#211628", "panel_border": "#38264a",
        "field_bg": "#1c1224", "field_border": "#3d2a52", "text": "#f2e9fb",
        "text_dim": "#b09cc9", "text_faint": "#7e6a97", "accent": "#e0aaff",
        "accent_strong": "#9333ea", "accent_strong_hover": "#a855f7", "success": "#86efac",
        "warning": "#fde047", "danger_bg": "#3a1830", "danger_text": "#f9a8d4", "danger_bg_hover": "#4d1f3f",
    },
    "forest": {
        "name": "Bosque", "bg": "#0e1712", "panel": "#15221b", "panel_border": "#254235",
        "field_bg": "#111d17", "field_border": "#274c3b", "text": "#e8f5ee",
        "text_dim": "#8fb0a0", "text_faint": "#638874", "accent": "#4ade80",
        "accent_strong": "#059669", "accent_strong_hover": "#10b981", "success": "#86efac",
        "warning": "#fbbf24", "danger_bg": "#3a1f1a", "danger_text": "#fca5a5", "danger_bg_hover": "#4d2820",
    },
    "light": {
        "name": "Claro", "bg": "#f4f6f9", "panel": "#ffffff", "panel_border": "#e1e6ee",
        "field_bg": "#ffffff", "field_border": "#cdd5e0", "text": "#1a2432",
        "text_dim": "#5c6b80", "text_faint": "#8996a8", "accent": "#2563eb",
        "accent_strong": "#2563eb", "accent_strong_hover": "#1d4ed8", "success": "#16a34a",
        "warning": "#d97706", "danger_bg": "#fde2e2", "danger_text": "#b91c1c", "danger_bg_hover": "#fbd0d0",
    },
}

DEFAULT_THEME = "navy"

def build_stylesheet(p):
    return f"""
* {{ font-family: 'Segoe UI', 'Ubuntu', sans-serif; }}
QWidget {{ background-color: {p['bg']}; color: {p['text']}; font-size: 13px; }}
QMainWindow, QDialog {{ background-color: {p['bg']}; }}
QLabel#title {{ font-size: 24px; font-weight: 700; color: {p['text']}; }}
QLabel#subtitle {{ font-size: 13px; color: {p['text_dim']}; }}
QLabel#sectionLabel {{ font-size: 13px; font-weight: 600; color: {p['accent']}; letter-spacing: 0.5px; }}
QLabel#fieldLabel {{ font-size: 12px; color: {p['text_dim']}; font-weight: 500; }}
QLabel#stepIndicator {{ color: {p['text_faint']}; font-size: 12px; font-weight: 600; }}

QFrame#panel {{ background-color: {p['panel']}; border: 1px solid {p['panel_border']}; border-radius: 14px; }}
QFrame#productRow {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; border-radius: 10px; }}
QFrame#productRow:hover {{ border: 1px solid {p['accent']}; }}

QFrame#card {{ background-color: {p['panel']}; border: 1px solid {p['panel_border']}; border-radius: 14px; }}
QFrame#card:hover {{ border: 1px solid {p['accent']}; background-color: {p['field_bg']}; }}
QFrame#cardDone {{ background-color: {p['panel']}; border: 1px solid {p['success']}; border-radius: 14px; }}
QFrame#cardDone:hover {{ border: 2px solid {p['success']}; }}

QLabel#cardTitle {{ font-size: 14px; font-weight: 600; color: {p['text']}; }}
QLabel#cardAmount {{ font-size: 20px; font-weight: 700; color: {p['accent']}; }}
QLabel#cardAmountDone {{ font-size: 20px; font-weight: 700; color: {p['success']}; }}
QLabel#cardStatusOK {{ color: {p['success']}; font-weight: 600; font-size: 12px; }}
QLabel#cardStatusPending {{ color: {p['warning']}; font-weight: 600; font-size: 12px; }}

QPushButton {{
    background-color: {p['accent_strong']}; color: white;
    border: none; border-radius: 9px; padding: 8px 16px; font-weight: 600;
}}
QPushButton:hover {{ background-color: {p['accent_strong_hover']}; }}
QPushButton:disabled {{ background-color: {p['field_border']}; color: {p['text_faint']}; }}

QPushButton#secondary {{ background-color: {p['field_bg']}; color: {p['text']}; border: 1px solid {p['field_border']}; }}
QPushButton#secondary:hover {{ background-color: {p['panel_border']}; }}

QPushButton#danger {{
    background-color: {p['danger_bg']}; color: {p['danger_text']};
    border-radius: 8px; font-weight: 700; padding: 4px;
}}
QPushButton#danger:hover {{ background-color: {p['danger_bg_hover']}; }}

QPushButton#filterActive {{ background-color: {p['accent_strong']}; color: white; border-radius: 8px; padding: 6px 16px; font-weight: 600; }}
QPushButton#filterInactive {{ background-color: transparent; color: {p['text_dim']}; border: 1px solid {p['panel_border']}; border-radius: 8px; padding: 6px 16px; font-weight: 600; }}
QPushButton#filterInactive:hover {{ background-color: {p['panel']}; }}

QLineEdit {{
    background-color: {p['field_bg']}; border: 1px solid {p['field_border']};
    border-radius: 8px; padding: 10px 12px; color: {p['text']}; selection-background-color: {p['accent_strong']};
}}
QLineEdit:focus {{ border: 1px solid {p['accent']}; }}

QComboBox {{
    background-color: {p['field_bg']}; border: 1px solid {p['field_border']};
    border-radius: 8px; padding: 10px 12px; color: {p['text']};
}}
QComboBox:focus {{ border: 1px solid {p['accent']}; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: top right; width: 28px; border-left: 1px solid {p['field_border']}; }}
QComboBox::down-arrow {{ 
    image: url('{DOWN_ARROW_PATH}');
    width: 12px; height: 12px;
}}
QComboBox QAbstractItemView {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; selection-background-color: {p['accent_strong']}; color: {p['text']}; outline: none; }}

QDoubleSpinBox, QSpinBox {{
    background-color: {p['field_bg']}; border: 1px solid {p['field_border']};
    border-radius: 8px; padding: 8px 30px 8px 12px; color: {p['text']}; selection-background-color: {p['accent_strong']};
}}
QDoubleSpinBox:focus, QSpinBox:focus {{ border: 1px solid {p['accent']}; }}

QDoubleSpinBox::up-button, QSpinBox::up-button {{
    subcontrol-origin: border; subcontrol-position: top right;
    width: 24px; border-left: 1px solid {p['field_border']}; border-bottom: 1px solid {p['field_border']};
    background-color: {p['field_border']}; border-top-right-radius: 7px;
}}
QDoubleSpinBox::up-button:hover, QSpinBox::up-button:hover {{ background-color: {p['accent_strong']}; }}

QDoubleSpinBox::down-button, QSpinBox::down-button {{
    subcontrol-origin: border; subcontrol-position: bottom right;
    width: 24px; border-left: 1px solid {p['field_border']};
    background-color: {p['field_border']}; border-bottom-right-radius: 7px;
}}
QDoubleSpinBox::down-button:hover, QSpinBox::down-button:hover {{ background-color: {p['accent_strong']}; }}

QDoubleSpinBox::up-arrow, QSpinBox::up-arrow {{ 
    image: url('{UP_ARROW_PATH}'); 
    width: 12px; height: 12px;
}}
QDoubleSpinBox::down-arrow, QSpinBox::down-arrow {{ 
    image: url('{DOWN_ARROW_PATH}'); 
    width: 12px; height: 12px;
}}

QTextEdit {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; border-radius: 8px; padding: 10px; color: {p['text']}; }}

QTableWidget {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; border-radius: 10px; gridline-color: {p['panel_border']}; }}
QHeaderView::section {{ background-color: {p['panel']}; color: {p['text_dim']}; padding: 8px; border: none; font-weight: 600; }}

QScrollArea {{ border: none; }}

QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{
    width: 20px; height: 20px;
    border: 1px solid {p['field_border']}; border-radius: 5px; background-color: {p['field_bg']};
}}
QCheckBox::indicator:checked {{
    background-color: {p['accent_strong']};
    border: 1px solid {p['accent_strong']};
    image: url('{CHECK_PATH}');
}}

QProgressBar {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; border-radius: 8px; height: 14px; text-align: center; color: {p['text']}; }}
QProgressBar::chunk {{ background-color: {p['accent']}; border-radius: 7px; }}

QListWidget {{ background-color: {p['field_bg']}; border: 1px solid {p['field_border']}; border-radius: 10px; padding: 6px; }}
QListWidget::item {{ padding: 8px; border-radius: 6px; }}
QListWidget::item:hover {{ background-color: {p['panel']}; }}

QScrollBar:vertical {{ background: transparent; width: 10px; }}
QScrollBar::handle:vertical {{ background: {p['field_border']}; border-radius: 5px; min-height: 30px; }}
QScrollBar::handle:vertical:hover {{ background: {p['text_faint']}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
"""

# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------

def month_label(index, start_year, start_month):
    if start_year and start_month:
        total_offset = (start_month - 1) + (index - 1)
        year = start_year + total_offset // 12
        month = total_offset % 12
        return f"{MESES_ES[month][:3]} {year}"
    return f"Mes {index}"

# ----------------------------------------------------------------------
# Data Manager
# ----------------------------------------------------------------------

class DataManager:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.data = {"config": None, "months": [], "incidencias": []}
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except Exception:
                pass

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def has_config(self):
        return self.data.get("config") is not None

    def set_config(self, total_amount, num_months, products, start_year=None, start_month=None):
        self.data["config"] = {
            "total_amount": total_amount, "num_months": num_months,
            "products": products, "start_year": start_year, "start_month": start_month,
        }
        self.rebuild_months()
        self.save()

    def rebuild_months(self):
        cfg = self.data["config"]
        monthly_total = cfg["total_amount"] / cfg["num_months"]

        old_months = {m["index"]: m for m in self.data.get("months", [])}
        new_months = []
        for i in range(1, cfg["num_months"] + 1):
            old = old_months.get(i)
            products = []
            for p in cfg["products"]:
                planned = round(monthly_total * p["percentage"] / 100, 2)
                actual = planned
                completed = False
                if old:
                    for op in old.get("products", []):
                        if op["name"] == p["name"]:
                            actual = op.get("actual_amount", planned)
                            completed = op.get("completed", False)
                products.append({
                    "name": p["name"], "percentage": p["percentage"],
                    "planned_amount": planned, "actual_amount": actual, "completed": completed,
                })
            new_months.append({
                "index": i, "label": month_label(i, cfg.get("start_year"), cfg.get("start_month")),
                "notes": old.get("notes", "") if old else "",
                "date_registered": old.get("date_registered") if old else None, "products": products,
            })
        self.data["months"] = new_months

    def get_month(self, index):
        for m in self.data["months"]:
            if m["index"] == index:
                return m
        return None

    def update_month(self, index, products, notes):
        m = self.get_month(index)
        if not m: return
        m["products"] = products
        m["notes"] = notes
        all_done = all(p["completed"] for p in products) and len(products) > 0
        m["date_registered"] = datetime.now().strftime("%Y-%m-%d %H:%M") if all_done else m.get("date_registered")
        self.save()

    def add_incidencia(self, text):
        self.data.setdefault("incidencias", []).append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "text": text,
        })
        self.save()

    def month_is_completed(self, m):
        return len(m["products"]) > 0 and all(p["completed"] for p in m["products"])

    def total_invested_actual(self):
        total = 0
        for m in self.data["months"]:
            if self.month_is_completed(m):
                total += sum(p["actual_amount"] for p in m["products"])
        return total

    def export_csv(self, filepath):
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Mes", "Producto", "% asignado", "Planificado (€)", "Aportado real (€)", "Hecho", "Notas del mes"])
            for m in self.data["months"]:
                for p in m["products"]:
                    writer.writerow([
                        m["label"], p["name"], f"{p['percentage']:.2f}",
                        f"{p['planned_amount']:.2f}", f"{p['actual_amount']:.2f}",
                        "Sí" if p["completed"] else "No", m.get("notes", "")
                    ])

# ----------------------------------------------------------------------
# Fila de producto (setup)
# ----------------------------------------------------------------------

class ProductRow(QFrame):
    removed = pyqtSignal(object)
    changed = pyqtSignal()

    def __init__(self, name="", percentage=0.0, monthly_total=0.0):
        super().__init__()
        self.setObjectName("productRow")
        self.monthly_total = monthly_total or 0.0
        self._syncing = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        self.name_edit = QLineEdit(name)
        self.name_edit.setPlaceholderText("Nombre del producto (ej. MSCI World)")
        self.name_edit.textChanged.connect(self.changed.emit)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setPrefix("€ ")
        self.amount_spin.setRange(0, 10_000_000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setFixedWidth(130)

        self.pct_spin = QDoubleSpinBox()
        self.pct_spin.setSuffix(" %")
        self.pct_spin.setRange(0, 100)
        self.pct_spin.setDecimals(2)
        self.pct_spin.setFixedWidth(110)
        self.pct_spin.setValue(percentage)

        self.amount_spin.setValue(round(self.monthly_total * percentage / 100, 2))
        self.amount_spin.valueChanged.connect(self._on_amount_changed)
        self.pct_spin.valueChanged.connect(self._on_pct_changed)

        self.remove_btn = QPushButton("✕")
        self.remove_btn.setObjectName("danger")
        self.remove_btn.setFixedSize(34, 34) 
        self.remove_btn.clicked.connect(lambda: self.removed.emit(self))

        layout.addWidget(self.name_edit, 3)
        layout.addWidget(self.amount_spin)
        layout.addWidget(self.pct_spin)
        layout.addWidget(self.remove_btn)

    def _on_amount_changed(self, value):
        if self._syncing: return
        self._syncing = True
        if self.monthly_total > 0:
            pct = min(value / self.monthly_total * 100, 100)
            self.pct_spin.setValue(round(pct, 2))
        self._syncing = False
        self.changed.emit()

    def _on_pct_changed(self, value):
        if self._syncing: return
        self._syncing = True
        amount = self.monthly_total * value / 100
        self.amount_spin.setValue(round(amount, 2))
        self._syncing = False
        self.changed.emit()

    def set_monthly_total(self, monthly_total):
        self.monthly_total = monthly_total or 0.0
        self._syncing = True
        amount = self.monthly_total * self.pct_spin.value() / 100
        self.amount_spin.setValue(round(amount, 2))
        self._syncing = False

    def get_data(self):
        return {
            "name": self.name_edit.text().strip() or "Producto sin nombre",
            "percentage": self.pct_spin.value(),
        }

# ----------------------------------------------------------------------
# Asistente de configuración
# ----------------------------------------------------------------------

class SetupDialog(QDialog):
    STEP_TITLES = ["Importe y duración", "Productos", "Resumen"]

    def __init__(self, parent=None, existing_config=None):
        super().__init__(parent)
        self.setWindowTitle("Configurar plan DCA")
        self.setMinimumSize(620, 560)
        self.product_rows = []
        self.result_config = None
        self.current_step = 0
        self.monthly_total = 20000 / 12

        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 24)
        outer.setSpacing(18)

        title = QLabel("Configura tu plan de aportaciones periódicas")
        title.setObjectName("title")
        title.setWordWrap(True)
        outer.addWidget(title)

        self.step_indicator = QLabel()
        self.step_indicator.setObjectName("stepIndicator")
        outer.addWidget(self.step_indicator)

        self.stack = QStackedWidget()
        outer.addWidget(self.stack, 1)

        self.stack.addWidget(self.build_step1(existing_config))
        self.stack.addWidget(self.build_step2())
        self.stack.addWidget(self.build_step3())

        nav_row = QHBoxLayout()
        self.back_btn = QPushButton("Atrás")
        self.back_btn.setObjectName("secondary")
        self.back_btn.clicked.connect(self.go_back)
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        self.next_btn = QPushButton("Siguiente")
        self.next_btn.clicked.connect(self.go_next)

        nav_row.addWidget(self.back_btn)
        nav_row.addWidget(cancel_btn)
        nav_row.addStretch()
        nav_row.addWidget(self.next_btn)
        outer.addLayout(nav_row)

        if existing_config and existing_config.get("products"):
            for p in existing_config["products"]:
                self.add_product_row(p["name"], p["percentage"])
        else:
            self.add_product_row("MSCI World", 70)
            self.add_product_row("Emerging Markets", 30)

        self.update_step_ui()

    def build_step1(self, existing_config):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(20)

        panel = QFrame()
        panel.setObjectName("panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(24, 24, 24, 24)
        panel_layout.setSpacing(18)

        row1 = QHBoxLayout()
        row1.setSpacing(20)
        col1 = QVBoxLayout()
        col1.setSpacing(6)
        col1.addWidget(self._field_label("Cantidad total a invertir (€)"))
        self.total_spin = QDoubleSpinBox()
        self.total_spin.setRange(0, 100_000_000)
        self.total_spin.setDecimals(2)
        self.total_spin.setValue(20000)
        col1.addWidget(self.total_spin)
        row1.addLayout(col1)

        col2 = QVBoxLayout()
        col2.setSpacing(6)
        col2.addWidget(self._field_label("Número de meses"))
        self.months_spin = QSpinBox()
        self.months_spin.setRange(1, 240)
        self.months_spin.setValue(12)
        col2.addWidget(self.months_spin)
        row1.addLayout(col2)
        panel_layout.addLayout(row1)

        self.monthly_preview = QLabel()
        self.monthly_preview.setStyleSheet("color:#7dd3fc; font-size: 14px; font-weight:600;")
        panel_layout.addWidget(self.monthly_preview)

        layout.addWidget(panel)

        panel2 = QFrame()
        panel2.setObjectName("panel")
        panel2_layout = QVBoxLayout(panel2)
        panel2_layout.setContentsMargins(24, 24, 24, 24)
        panel2_layout.setSpacing(14)

        self.use_dates_chk = QCheckBox("Etiquetar los meses con fecha real")
        panel2_layout.addWidget(self.use_dates_chk)

        dates_row = QHBoxLayout()
        dates_row.setSpacing(20)
        dcol1 = QVBoxLayout()
        dcol1.addWidget(self._field_label("Mes de inicio"))
        self.start_month_combo = QComboBox()
        self.start_month_combo.addItems(MESES_ES)
        dcol1.addWidget(self.start_month_combo)
        dates_row.addLayout(dcol1)

        dcol2 = QVBoxLayout()
        dcol2.addWidget(self._field_label("Año de inicio"))
        self.start_year_spin = QSpinBox()
        self.start_year_spin.setRange(2000, 2100)
        self.start_year_spin.setValue(datetime.now().year)
        dcol2.addWidget(self.start_year_spin)
        dates_row.addLayout(dcol2)
        panel2_layout.addLayout(dates_row)

        layout.addWidget(panel2)
        layout.addStretch()

        if existing_config:
            self.total_spin.setValue(existing_config["total_amount"])
            self.months_spin.setValue(existing_config["num_months"])
            if existing_config.get("start_year") and existing_config.get("start_month"):
                self.use_dates_chk.setChecked(True)
                self.start_year_spin.setValue(existing_config["start_year"])
                self.start_month_combo.setCurrentIndex(existing_config["start_month"] - 1)

        self.total_spin.valueChanged.connect(self.update_step1_preview)
        self.months_spin.valueChanged.connect(self.update_step1_preview)
        self.update_step1_preview()

        return w

    def _field_label(self, text):
        lbl = QLabel(text)
        lbl.setObjectName("fieldLabel")
        return lbl

    def update_step1_preview(self):
        total = self.total_spin.value()
        months = self.months_spin.value()
        monthly = total / months if months else 0
        self.monthly_preview.setText(f"→ Aportación mensual total: {monthly:,.2f} €")
        self.monthly_total = monthly
        for row in self.product_rows:
            row.set_monthly_total(monthly)

    def build_step2(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(14)

        header = QHBoxLayout()
        lbl = QLabel("Reparte el 100% entre tus productos")
        lbl.setObjectName("sectionLabel")
        header.addWidget(lbl)
        header.addStretch()
        add_btn = QPushButton("+ Añadir producto")
        add_btn.setObjectName("secondary")
        add_btn.clicked.connect(lambda: self.add_product_row())
        header.addWidget(add_btn)
        layout.addLayout(header)

        hint = QLabel("Puedes ajustar el importe en € o el porcentaje — se recalculan automáticamente.")
        hint.setObjectName("fieldLabel")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.products_scroll = QScrollArea()
        self.products_scroll.setWidgetResizable(True)
        products_holder = QWidget()
        self.products_container = QVBoxLayout(products_holder)
        self.products_container.setSpacing(10)
        self.products_container.addStretch()
        self.products_scroll.setWidget(products_holder)
        layout.addWidget(self.products_scroll, 1)

        self.pct_progress = QProgressBar()
        self.pct_progress.setRange(0, 100)
        self.pct_progress.setTextVisible(True)
        layout.addWidget(self.pct_progress)

        self.pct_summary = QLabel("")
        layout.addWidget(self.pct_summary)

        return w

    def add_product_row(self, name="", percentage=0.0):
        row = ProductRow(name, percentage, monthly_total=self.monthly_total)
        row.removed.connect(self.remove_product_row)
        row.changed.connect(self.update_step2_preview)
        self.product_rows.append(row)
        self.products_container.insertWidget(self.products_container.count() - 1, row)
        self.update_step2_preview()

    def remove_product_row(self, row):
        self.product_rows.remove(row)
        self.products_container.removeWidget(row)
        row.deleteLater()
        self.update_step2_preview()

    def update_step2_preview(self):
        total_pct = sum(r.pct_spin.value() for r in self.product_rows)
        self.pct_progress.setValue(int(min(total_pct, 100)))
        color = "#4ade80" if abs(total_pct - 100) < 0.01 else "#f87171"
        self.pct_summary.setText(f"Suma de porcentajes: {total_pct:.2f}% (debe ser 100%)")
        self.pct_summary.setStyleSheet(f"color: {color}; font-weight: 600;")

    def build_step3(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setSpacing(14)

        lbl = QLabel("Revisa tu plan antes de guardarlo")
        lbl.setObjectName("sectionLabel")
        layout.addWidget(lbl)

        self.summary_panel = QFrame()
        self.summary_panel.setObjectName("panel")
        self.summary_layout = QVBoxLayout(self.summary_panel)
        self.summary_layout.setContentsMargins(24, 24, 24, 24)
        self.summary_layout.setSpacing(10)
        layout.addWidget(self.summary_panel)
        layout.addStretch()

        return w

    def refresh_summary(self):
        while self.summary_layout.count():
            item = self.summary_layout.takeAt(0)
            wgt = item.widget()
            if wgt: wgt.deleteLater()

        total = self.total_spin.value()
        months = self.months_spin.value()
        monthly = total / months if months else 0

        header_lbl = QLabel(f"{total:,.2f} € en {months} meses  ·  {monthly:,.2f} € / mes")
        header_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #f1f8ff;")
        self.summary_layout.addWidget(header_lbl)

        if self.use_dates_chk.isChecked():
            start_lbl = QLabel(f"Empieza en {self.start_month_combo.currentText()} {self.start_year_spin.value()}")
            start_lbl.setObjectName("fieldLabel")
            self.summary_layout.addWidget(start_lbl)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background-color:#1e3a52;")
        self.summary_layout.addWidget(line)

        for r in self.product_rows:
            d = r.get_data()
            amount = monthly * d["percentage"] / 100
            row_lbl = QLabel(f"{d['name']}  —  {d['percentage']:.2f}%  →  {amount:,.2f} € / mes")
            self.summary_layout.addWidget(row_lbl)

    def update_step_ui(self):
        self.stack.setCurrentIndex(self.current_step)
        self.step_indicator.setText(f"Paso {self.current_step + 1} de 3 — {self.STEP_TITLES[self.current_step]}")
        self.back_btn.setVisible(self.current_step > 0)
        self.next_btn.setText("Guardar plan" if self.current_step == 2 else "Siguiente")
        if self.current_step == 2:
            self.refresh_summary()

    def go_back(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.update_step_ui()

    def go_next(self):
        if self.current_step == 0:
            if self.total_spin.value() <= 0:
                QMessageBox.warning(self, "Falta la cantidad", "Indica una cantidad total mayor que 0.")
                return
            self.current_step = 1
            self.update_step_ui()
        elif self.current_step == 1:
            if not self.product_rows:
                QMessageBox.warning(self, "Faltan productos", "Añade al menos un producto.")
                return
            total_pct = sum(r.pct_spin.value() for r in self.product_rows)
            if abs(total_pct - 100) > 0.01:
                QMessageBox.warning(self, "Porcentajes incorrectos", f"Los porcentajes deben sumar 100%. Actualmente suman {total_pct:.2f}%.")
                return
            self.current_step = 2
            self.update_step_ui()
        else:
            self.on_save()

    def on_save(self):
        products = [r.get_data() for r in self.product_rows]
        start_year = self.start_year_spin.value() if self.use_dates_chk.isChecked() else None
        start_month = self.start_month_combo.currentIndex() + 1 if self.use_dates_chk.isChecked() else None
        self.result_config = {
            "total_amount": self.total_spin.value(),
            "num_months": self.months_spin.value(),
            "products": products, "start_year": start_year, "start_month": start_month,
        }
        self.accept()

# ----------------------------------------------------------------------
# Tarjeta de mes
# ----------------------------------------------------------------------

class MonthCard(QFrame):
    clicked = pyqtSignal(int)

    def __init__(self, month_data, is_completed):
        super().__init__()
        self.month_index = month_data["index"]
        self.setObjectName("cardDone" if is_completed else "card")
        self.setFixedSize(210, 140)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(6)

        title = QLabel(month_data["label"])
        title.setObjectName("cardTitle")
        layout.addWidget(title)

        total_planned = sum(p["planned_amount"] for p in month_data["products"])
        amount_label = QLabel(f"{total_planned:,.2f} €")
        amount_label.setObjectName("cardAmountDone" if is_completed else "cardAmount")
        layout.addWidget(amount_label)

        status_label = QLabel("✔  Registrado" if is_completed else "○  Pendiente")
        status_label.setObjectName("cardStatusOK" if is_completed else "cardStatusPending")
        layout.addWidget(status_label)
        layout.addStretch()

        if month_data.get("notes"):
            note_hint = QLabel("📝 Con notas")
            note_hint.setStyleSheet("color:#5b7590; font-size: 11px;")
            layout.addWidget(note_hint)

    def mousePressEvent(self, event):
        self.clicked.emit(self.month_index)

# ----------------------------------------------------------------------
# Detalle de mes
# ----------------------------------------------------------------------

class MonthDetailDialog(QDialog):
    def __init__(self, parent, data_manager: DataManager, month_index: int):
        super().__init__(parent)
        self.dm = data_manager
        self.month = self.dm.get_month(month_index)
        self.setWindowTitle(self.month["label"])
        self.setMinimumSize(700, 480) 

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 22)
        layout.setSpacing(16)

        title = QLabel(self.month["label"])
        title.setObjectName("title")
        layout.addWidget(title)

        self.table = QTableWidget(len(self.month["products"]), 5)
        self.table.setHorizontalHeaderLabels(["Producto", "%", "Planificado (€)", "Aportado real (€)", "Hecho"])
        
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(min(48 * (len(self.month["products"]) + 1), 260))

        self.actual_edits = []
        self.check_boxes = []

        for row, p in enumerate(self.month["products"]):
            name_item = QTableWidgetItem(p["name"])
            name_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.table.setItem(row, 0, name_item)

            pct_item = QTableWidgetItem(f"{p['percentage']:.2f}%")
            pct_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.table.setItem(row, 1, pct_item)

            planned_item = QTableWidgetItem(f"{p['planned_amount']:.2f}")
            planned_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.table.setItem(row, 2, planned_item)

            actual_spin = QDoubleSpinBox()
            actual_spin.setRange(0, 10_000_000)
            actual_spin.setDecimals(2)
            actual_spin.setValue(p["actual_amount"])
            self.table.setCellWidget(row, 3, actual_spin)
            self.actual_edits.append(actual_spin)

            chk = QCheckBox()
            chk.setChecked(p["completed"])
            chk_wrap = QWidget()
            chk_layout = QHBoxLayout(chk_wrap)
            chk_layout.addWidget(chk)
            chk_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            chk_layout.setContentsMargins(0, 0, 0, 0)
            self.table.setCellWidget(row, 4, chk_wrap)
            self.check_boxes.append(chk)

        layout.addWidget(self.table)

        btn_mark_all = QPushButton("✨ Marcar todo como planeado")
        btn_mark_all.setObjectName("secondary")
        btn_mark_all.clicked.connect(self.mark_all)
        layout.addWidget(btn_mark_all)

        notes_label = QLabel("Notas / imprevistos / aclaraciones de este mes")
        notes_label.setObjectName("fieldLabel")
        layout.addWidget(notes_label)
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Ej: retraso en la orden por mantenimiento del broker...")
        self.notes_edit.setText(self.month.get("notes", ""))
        self.notes_edit.setFixedHeight(90)
        layout.addWidget(self.notes_edit)

        if self.month.get("date_registered"):
            reg_label = QLabel(f"Última actualización: {self.month['date_registered']}")
            reg_label.setStyleSheet("color:#5b7590; font-size: 11px;")
            layout.addWidget(reg_label)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Cerrar")
        close_btn.setObjectName("secondary")
        close_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Guardar mes")
        save_btn.clicked.connect(self.on_save)
        btn_row.addWidget(close_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def mark_all(self):
        for i, p in enumerate(self.month["products"]):
            self.actual_edits[i].setValue(p["planned_amount"])
            self.check_boxes[i].setChecked(True)

    def on_save(self):
        products = []
        for row, p in enumerate(self.month["products"]):
            products.append({
                "name": p["name"], "percentage": p["percentage"], "planned_amount": p["planned_amount"],
                "actual_amount": self.actual_edits[row].value(), "completed": self.check_boxes[row].isChecked(),
            })
        self.dm.update_month(self.month["index"], products, self.notes_edit.toPlainText())
        self.accept()

# ----------------------------------------------------------------------
# Diálogo de incidencias
# ----------------------------------------------------------------------

class IncidenciasDialog(QDialog):
    def __init__(self, parent, data_manager: DataManager):
        super().__init__(parent)
        self.dm = data_manager
        self.setWindowTitle("Incidencias / imprevistos generales")
        self.setMinimumSize(500, 460)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 22)
        layout.setSpacing(14)

        title = QLabel("Incidencias generales")
        title.setObjectName("title")
        layout.addWidget(title)

        subtitle = QLabel("Para notas que no pertenecen a un mes concreto")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)

        self.list_widget = QListWidget()
        self.reload_list()
        layout.addWidget(self.list_widget, 1)

        self.new_text = QTextEdit()
        self.new_text.setPlaceholderText("Describe el imprevisto o aclaración...")
        self.new_text.setFixedHeight(80)
        layout.addWidget(self.new_text)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Cerrar")
        close_btn.setObjectName("secondary")
        close_btn.clicked.connect(self.accept)
        add_btn = QPushButton("Añadir")
        add_btn.clicked.connect(self.on_add)
        btn_row.addWidget(close_btn)
        btn_row.addWidget(add_btn)
        layout.addLayout(btn_row)

    def reload_list(self):
        self.list_widget.clear()
        for inc in reversed(self.dm.data.get("incidencias", [])):
            item = QListWidgetItem(f"{inc['date']}\n{inc['text']}")
            self.list_widget.addItem(item)

    def on_add(self):
        text = self.new_text.toPlainText().strip()
        if not text: return
        self.dm.add_incidencia(text)
        self.new_text.clear()
        self.reload_list()

# ----------------------------------------------------------------------
# Ajustes de Tema
# ----------------------------------------------------------------------

class ThemeOption(QFrame):
    selected = pyqtSignal(str)
    def __init__(self, key, palette, is_current):
        super().__init__()
        self.key = key
        self.setObjectName("panel")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(64)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(14)

        for color_key in ("bg", "accent_strong", "accent", "success"):
            chip = QFrame()
            chip.setFixedSize(22, 22)
            chip.setStyleSheet(f"background-color: {palette[color_key]}; border-radius: 6px; border: 1px solid {palette['panel_border']};")
            layout.addWidget(chip)

        name_lbl = QLabel(palette["name"])
        name_lbl.setStyleSheet(f"color: {palette['text']}; font-weight: 600; font-size: 14px;")
        layout.addWidget(name_lbl)
        layout.addStretch()

        if is_current:
            check_lbl = QLabel("✔ Activo")
            check_lbl.setStyleSheet(f"color: {palette['success']}; font-weight: 600;")
            layout.addWidget(check_lbl)

        border_color = palette["accent"] if is_current else palette["panel_border"]
        self.setStyleSheet(f"QFrame#panel {{ background-color: {palette['panel']}; border: 1px solid {border_color}; border-radius: 12px; }}")

    def mousePressEvent(self, event):
        self.selected.emit(self.key)

class SettingsDialog(QDialog):
    def __init__(self, parent, data_manager: DataManager):
        super().__init__(parent)
        self.dm = data_manager
        self.setWindowTitle("Ajustes")
        self.setMinimumSize(460, 420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 22)
        layout.setSpacing(14)

        title = QLabel("Ajustes")
        title.setObjectName("title")
        layout.addWidget(title)

        self.options_container = QVBoxLayout()
        self.options_container.setSpacing(10)
        layout.addLayout(self.options_container)
        layout.addStretch()

        self.rebuild_options()
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Cerrar")
        close_btn.setObjectName("secondary")
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def rebuild_options(self):
        while self.options_container.count():
            item = self.options_container.takeAt(0)
            w = item.widget()
            if w: w.deleteLater()

        current_key = self.dm.data.get("settings", {}).get("theme", DEFAULT_THEME)
        for key, palette in THEMES.items():
            option = ThemeOption(key, palette, is_current=(key == current_key))
            option.selected.connect(self.apply_theme)
            self.options_container.addWidget(option)

    def apply_theme(self, key):
        self.dm.data.setdefault("settings", {})["theme"] = key
        self.dm.save()
        app = QApplication.instance()
        app.setStyleSheet(build_stylesheet(THEMES[key]))
        self.rebuild_options()

# ----------------------------------------------------------------------
# Ventana principal
# ----------------------------------------------------------------------

class MainWindow(QMainWindow):
    def __init__(self, data_manager=None):
        super().__init__()
        self.dm = data_manager if data_manager is not None else DataManager()
        self.current_filter = "all"
        self.setWindowTitle("DCA Tracker")
        self.resize(1000, 700)

        self.central = QWidget()
        self.setCentralWidget(self.central)
        self.main_layout = QVBoxLayout(self.central)
        self.main_layout.setContentsMargins(28, 24, 28, 24)
        self.main_layout.setSpacing(20)

        self.build_header()
        self.build_summary_panel()
        self.build_filters()

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.cards_container = QWidget()
        self.cards_grid = QGridLayout(self.cards_container)
        self.cards_grid.setSpacing(18)
        self.cards_grid.setContentsMargins(2, 2, 2, 2)
        self.scroll.setWidget(self.cards_container)
        self.main_layout.addWidget(self.scroll, 1)

        if not self.dm.has_config():
            self.open_setup(first_time=True)
        else:
            self.refresh()

    def build_header(self):
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(4)
        title = QLabel("Mi plan DCA")
        title.setObjectName("title")
        self.subtitle = QLabel("")
        self.subtitle.setObjectName("subtitle")
        title_box.addWidget(title)
        title_box.addWidget(self.subtitle)
        header.addLayout(title_box)

        header.addStretch()
        settings_btn = QPushButton("Ajustes")
        settings_btn.setObjectName("secondary")
        settings_btn.clicked.connect(self.open_settings)
        header.addWidget(settings_btn)

        export_btn = QPushButton("Exportar CSV")
        export_btn.setObjectName("secondary")
        export_btn.clicked.connect(self.export_csv)
        header.addWidget(export_btn)

        incidencias_btn = QPushButton("Incidencias")
        incidencias_btn.setObjectName("secondary")
        incidencias_btn.clicked.connect(self.open_incidencias)
        header.addWidget(incidencias_btn)

        reconfig_btn = QPushButton("Reconfigurar plan")
        reconfig_btn.clicked.connect(lambda: self.open_setup(first_time=False))
        header.addWidget(reconfig_btn)

        self.main_layout.addLayout(header)

    def open_incidencias(self):
        if not self.dm.has_config():
            QMessageBox.information(self, "Sin plan", "Configura primero tu plan DCA.")
            return
        dlg = IncidenciasDialog(self, self.dm)
        dlg.exec()

    def open_settings(self):
        dlg = SettingsDialog(self, self.dm)
        dlg.exec()

    def build_summary_panel(self):
        self.summary_panel = QFrame()
        self.summary_panel.setObjectName("panel")
        layout = QVBoxLayout(self.summary_panel)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(10)

        top_row = QHBoxLayout()
        self.summary_amounts_lbl = QLabel("")
        self.summary_amounts_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #f1f8ff;")
        top_row.addWidget(self.summary_amounts_lbl)
        top_row.addStretch()
        self.summary_pct_lbl = QLabel("")
        self.summary_pct_lbl.setStyleSheet("color:#7dd3fc; font-weight:600;")
        top_row.addWidget(self.summary_pct_lbl)
        layout.addLayout(top_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)

        self.main_layout.addWidget(self.summary_panel)

    def build_filters(self):
        filters_row = QHBoxLayout()
        filters_row.setSpacing(10)

        self.filter_buttons = {}
        for key, text in [("all", "Todos"), ("pending", "Pendientes"), ("done", "Completados")]:
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, k=key: self.set_filter(k))
            filters_row.addWidget(btn)
            self.filter_buttons[key] = btn

        filters_row.addStretch()
        self.main_layout.addLayout(filters_row)
        self.update_filter_styles()

    def set_filter(self, key):
        self.current_filter = key
        self.update_filter_styles()
        self.refresh()

    def update_filter_styles(self):
        for key, btn in self.filter_buttons.items():
            btn.setObjectName("filterActive" if key == self.current_filter else "filterInactive")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def open_setup(self, first_time):
        existing = self.dm.data.get("config") if not first_time else None
        dlg = SetupDialog(self, existing_config=existing)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_config:
            cfg = dlg.result_config
            self.dm.set_config(cfg["total_amount"], cfg["num_months"], cfg["products"],
                                cfg.get("start_year"), cfg.get("start_month"))
            self.refresh()
        elif first_time and not self.dm.has_config():
            sys.exit(0)

    def open_month_detail(self, month_index):
        dlg = MonthDetailDialog(self, self.dm, month_index)
        dlg.exec()
        self.refresh()

    def export_csv(self):
        if not self.dm.has_config():
            QMessageBox.information(self, "Sin plan", "Configura primero tu plan DCA.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Exportar CSV", "dca_export.csv", "CSV (*.csv)")
        if path:
            self.dm.export_csv(path)
            QMessageBox.information(self, "Exportado", f"Datos exportados a:\n{path}")

    def refresh(self):
        while self.cards_grid.count():
            item = self.cards_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

        cfg = self.dm.data["config"]
        objetivo = cfg["total_amount"]
        invertido = self.dm.total_invested_actual()
        pct = min(invertido / objetivo * 100, 100) if objetivo else 0

        self.subtitle.setText(f"{cfg['num_months']} meses  ·  {', '.join(p['name'] for p in cfg['products'])}")
        self.summary_amounts_lbl.setText(f"{invertido:,.2f} € invertidos de {objetivo:,.2f} €  ·  restan {max(objetivo - invertido, 0):,.2f} €")
        self.summary_pct_lbl.setText(f"{pct:.1f}%")
        self.progress_bar.setValue(int(pct))

        months = self.dm.data["months"]
        if self.current_filter == "pending":
            months = [m for m in months if not self.dm.month_is_completed(m)]
        elif self.current_filter == "done":
            months = [m for m in months if self.dm.month_is_completed(m)]

        cols = 4
        for i, month in enumerate(months):
            is_completed = self.dm.month_is_completed(month)
            card = MonthCard(month, is_completed)
            card.clicked.connect(self.open_month_detail)
            row, col = divmod(i, cols)
            self.cards_grid.addWidget(card, row, col)

        if not months:
            empty_lbl = QLabel("No hay meses que coincidan con este filtro.")
            empty_lbl.setObjectName("subtitle")
            self.cards_grid.addWidget(empty_lbl, 0, 0)

# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():
    dm = DataManager()
    app = QApplication(sys.argv)
    app.setStyle("Fusion") 
    theme_key = dm.data.get("settings", {}).get("theme", DEFAULT_THEME)
    if theme_key not in THEMES:
        theme_key = DEFAULT_THEME
    app.setStyleSheet(build_stylesheet(THEMES[theme_key]))
    win = MainWindow(dm)
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()