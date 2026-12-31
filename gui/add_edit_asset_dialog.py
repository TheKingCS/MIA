"""
gui.add_edit_asset_dialog
============================

Small dialog for creating or editing a single maintenance asset
(vehicle, mower, appliance, ...), used by modules/maintenance/module.py.
Same shape as gui/add_edit_journal_entry_dialog.py (QDialog + shared
app-level theme + QDialogButtonBox, validate-then-expose-via-properties
on accept) — name/category/notes plus purchase-date/serial/manufacturer/
model instead of title/tags/body.

The documents (receipts/warranties/manuals) list is only shown/enabled
in edit mode (asset is not None) — a brand-new asset has no asset_id yet
to copy files into, same precondition as gui/trip_detail_dialog.py's
Photos section, which this mirrors exactly (Add/Remove/Open buttons over
a QListWidget, QFileDialog.getOpenFileNames to import, immediate effect
via context.maintenance.add_document()/remove_document() rather than
batched until OK — same as Trip's photo add/remove).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QDate, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from core.ownership import SHARED_LABEL, owner_choices
from core.maintenance_manager import ASSET_CATEGORIES, MaintenanceAsset, MaintenanceManager
from core.region import symbol

_ISO_DATE_FORMAT = "yyyy-MM-dd"


class AddEditAssetDialog(QDialog):
    """Adding or editing an asset: name, category, belongs to, manufacturer, model, serial number, purchase date, purchase price, warranty until, notes, documents, latest usage."""
    def __init__(
        self,
        parent=None,
        asset: Optional[MaintenanceAsset] = None,
        maintenance: Optional[MaintenanceManager] = None,
        context=None,
    ) -> None:
        """The fields with OK and Cancel; editing, they start from the asset given."""
        super().__init__(parent)
        self.setWindowTitle("Edit Asset" if asset is not None else "New Asset")
        self.setFixedSize(380, 820)
        self._asset = asset
        self._maintenance = maintenance
        self._context = context

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Name:"))
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("e.g. 2019 Ford F-150, Lawn Mower, Trek E-Bike")
        layout.addWidget(self.name_edit)

        layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(ASSET_CATEGORIES)
        layout.addWidget(self.category_combo)

        # Whose is it (core/ownership.py): shared by the household, or one person's.
        layout.addWidget(QLabel("Belongs to:"))
        self.owner_combo = QComboBox()
        for label, owner_id in (owner_choices(context) if context is not None else [(SHARED_LABEL, None)]):
            self.owner_combo.addItem(label, owner_id)
        layout.addWidget(self.owner_combo)

        layout.addWidget(QLabel("Manufacturer:"))
        self.manufacturer_edit = QLineEdit()
        self.manufacturer_edit.setPlaceholderText("optional")
        layout.addWidget(self.manufacturer_edit)

        layout.addWidget(QLabel("Model:"))
        self.model_edit = QLineEdit()
        self.model_edit.setPlaceholderText("optional")
        layout.addWidget(self.model_edit)

        # DEC-0307: what its maintenance schedule goes by. The reading is logged when OK is pressed; blank logs none.
        layout.addWidget(QLabel("Model Year:"))
        self.year_edit = QLineEdit()
        self.year_edit.setPlaceholderText("optional, e.g. 2015")
        layout.addWidget(self.year_edit)

        layout.addWidget(QLabel("Mileage Now (or hours, for a machine):"))
        self.meter_edit = QLineEdit()
        self.meter_edit.setPlaceholderText("optional, e.g. 60,000")
        layout.addWidget(self.meter_edit)

        layout.addWidget(QLabel("Serial Number:"))
        self.serial_edit = QLineEdit()
        self.serial_edit.setPlaceholderText("optional")
        layout.addWidget(self.serial_edit)

        self._purchase_date_cleared = True  # set before the widget below so its first dateChanged fire is safe

        layout.addWidget(QLabel("Purchase Date:"))
        purchase_row = QHBoxLayout()
        self.purchase_date_edit = QDateEdit()
        self.purchase_date_edit.setCalendarPopup(True)
        self.purchase_date_edit.setDisplayFormat(_ISO_DATE_FORMAT)
        self.purchase_date_edit.setDate(QDate.currentDate())
        self.purchase_date_edit.dateChanged.connect(self._on_purchase_date_changed)
        purchase_row.addWidget(self.purchase_date_edit)
        self.purchase_date_clear_button = QPushButton("Clear")
        self.purchase_date_clear_button.clicked.connect(self._on_clear_purchase_date)
        purchase_row.addWidget(self.purchase_date_clear_button)
        layout.addLayout(purchase_row)

        # Finance #2: counts toward its cost of ownership (Budget → Builds & Tools).
        layout.addWidget(QLabel(f"Purchase Price ({symbol()}, optional):"))
        self.purchase_price_spin = QDoubleSpinBox()
        self.purchase_price_spin.setRange(0, 10_000_000)
        self.purchase_price_spin.setDecimals(2)
        self.purchase_price_spin.setSpecialValueText("Unknown")
        layout.addWidget(self.purchase_price_spin)

        layout.addWidget(QLabel("Warranty Until (YYYY-MM-DD, optional):"))
        self.warranty_edit = QLineEdit()
        self.warranty_edit.setPlaceholderText("e.g. 2029-05-02")
        layout.addWidget(self.warranty_edit)

        layout.addWidget(QLabel("Notes:"))
        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Notes (optional)")
        self.notes_edit.setFixedHeight(70)
        layout.addWidget(self.notes_edit)

        if asset is not None:
            layout.addWidget(QLabel("Latest Usage:"))
            self._usage_label = QLabel("")
            self._usage_label.setWordWrap(True)
            self._usage_label.setObjectName("SubtitleLabel")
            layout.addWidget(self._usage_label)
        else:
            self._usage_label = None

        if asset is not None:
            documents_title = QLabel("Documents (receipts, warranties, manuals):")
            layout.addWidget(documents_title)

            self._document_list = QListWidget()
            layout.addWidget(self._document_list, stretch=1)

            document_buttons = QHBoxLayout()
            add_doc_button = QPushButton("Add…")
            add_doc_button.clicked.connect(self._on_add_documents)
            document_buttons.addWidget(add_doc_button)

            open_doc_button = QPushButton("Open Selected")
            open_doc_button.clicked.connect(self._on_open_document)
            document_buttons.addWidget(open_doc_button)

            remove_doc_button = QPushButton("Remove Selected")
            remove_doc_button.clicked.connect(self._on_remove_document)
            document_buttons.addWidget(remove_doc_button)
            layout.addLayout(document_buttons)
        else:
            self._document_list = None

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._prefill(asset)
        if asset is not None:
            self._refresh_document_list()
            self._refresh_usage_label()

        self._name: str = ""
        self._category: str = ASSET_CATEGORIES[0]
        self._notes: str = ""
        self._purchase_date: str = ""
        self._serial_number: str = ""
        self._manufacturer: str = ""
        self._model: str = ""
        self._purchase_price: float = 0.0
        self._warranty_until: str = ""
        self._year: Optional[int] = None
        self._meter_now: Optional[float] = None

    def _prefill(self, asset: Optional[MaintenanceAsset]) -> None:
        """Fills the fields from the asset being edited, when there is one."""
        if asset is not None:
            self.name_edit.setText(asset.name)
            index = self.owner_combo.findData(asset.owner_profile_id)
            if index != -1:
                self.owner_combo.setCurrentIndex(index)
            if asset.category in ASSET_CATEGORIES:
                self.category_combo.setCurrentText(asset.category)
            self.notes_edit.setPlainText(asset.notes)
            self.manufacturer_edit.setText(asset.manufacturer)
            self.model_edit.setText(asset.model)
            self.year_edit.setText(str(asset.year or ""))
            self.serial_edit.setText(asset.serial_number)
            self.purchase_price_spin.setValue(asset.purchase_price)
            self.warranty_edit.setText(asset.warranty_until)
            if asset.purchase_date:
                self.purchase_date_edit.setDate(QDate.fromString(asset.purchase_date, _ISO_DATE_FORMAT))
                self._purchase_date_cleared = False

    def _on_purchase_date_changed(self, _new_date: QDate) -> None:
        """Picking a purchase date undoes Clear (the date counts again)."""
        self._purchase_date_cleared = False

    def _on_clear_purchase_date(self) -> None:
        """Clears the purchase date: the box goes back to today without counting as picked, and none is saved."""
        self.purchase_date_edit.blockSignals(True)
        self.purchase_date_edit.setDate(QDate.currentDate())
        self.purchase_date_edit.blockSignals(False)
        self._purchase_date_cleared = True

    def _refresh_usage_label(self) -> None:
        """Read-only glance at every meter this asset has logged usage
        under (via modules/maintenance/module.py's "Log Usage…" action) —
        not editable here, just a summary; logging happens on the Assets
        tab, not inside this dialog."""
        if self._usage_label is None or self._asset is None or self._maintenance is None:
            return
        names = self._maintenance.asset_meter_names(self._asset.asset_id)
        if not names:
            self._usage_label.setText("No usage logged yet.")
            return
        parts = []
        for name in names:
            readings = self._maintenance.asset_readings(self._asset.asset_id, name)
            if not readings:
                continue
            latest = readings[-1]
            unit = f" {latest.unit}" if latest.unit else ""
            parts.append(f"{name}: {latest.value:g}{unit} ({latest.timestamp[:10]})")
        self._usage_label.setText("  ·  ".join(parts) if parts else "No usage logged yet.")

    def _refresh_document_list(self) -> None:
        """Lists the asset's attached documents (none for a new asset)."""
        self._document_list.clear()
        if self._asset is None:
            return
        for filename in self._asset.documents:
            self._document_list.addItem(QListWidgetItem(filename))

    def _on_add_documents(self) -> None:
        """Attaches documents picked from disk (PDFs and photos) to the asset being edited."""
        if self._asset is None or self._maintenance is None:
            return
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "Add Document(s)", "", "Documents (*.pdf *.png *.jpg *.jpeg);;All Files (*)"
        )
        for file_path in file_paths:
            self._maintenance.add_document(self._asset.asset_id, Path(file_path))
        self._refresh_document_list()

    def _on_open_document(self) -> None:
        """Opens the selected document in its usual app."""
        if self._asset is None or self._maintenance is None:
            return
        item = self._document_list.currentItem()
        if item is None:
            return
        path = self._maintenance.document_path(self._asset.asset_id, item.text())
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))

    def _on_remove_document(self) -> None:
        """Removes the selected document from the asset."""
        if self._asset is None or self._maintenance is None:
            return
        item = self._document_list.currentItem()
        if item is None:
            return
        self._maintenance.remove_document(self._asset.asset_id, item.text())
        self._refresh_document_list()

    def _on_accept(self) -> None:
        """Keeps what was entered (no purchase date when cleared) and closes; an empty name is pointed out in its box, and a warranty date not in YYYY-MM-DD form, a year that can't be one or a
        mileage that isn't a number is said, instead."""
        name = self.name_edit.text().strip()
        if not name:
            self.name_edit.setPlaceholderText("Name can't be empty!")
            return

        self._name = name
        self._category = self.category_combo.currentText()
        self._notes = self.notes_edit.toPlainText().strip()
        self._manufacturer = self.manufacturer_edit.text().strip()
        self._model = self.model_edit.text().strip()
        self._serial_number = self.serial_edit.text().strip()
        self._purchase_date = "" if self._purchase_date_cleared else self.purchase_date_edit.date().toString(_ISO_DATE_FORMAT)
        self._purchase_price = self.purchase_price_spin.value()
        warranty = self.warranty_edit.text().strip()
        if warranty and not QDate.fromString(warranty, _ISO_DATE_FORMAT).isValid():
            QMessageBox.warning(self, "Warranty Until", "Use the form YYYY-MM-DD, e.g. 2029-05-02, or leave it empty.")
            return
        self._warranty_until = warranty
        year, meter = self.year_edit.text().strip(), self.meter_edit.text().replace(",", "").strip()
        if year and not (year.isdigit() and 1900 <= int(year) <= QDate.currentDate().year() + 2):
            QMessageBox.warning(self, "Model Year", "Give the year as four digits, e.g. 2015, or leave it empty.")
            return
        if meter and not re.fullmatch(r"\d+(?:\.\d+)?", meter):
            QMessageBox.warning(self, "Mileage Now", "Give the mileage or hours as a number, or leave it empty.")
            return
        self._year = int(year) if year else None
        self._meter_now = float(meter) if meter else None
        self.accept()

    @property
    def entered_year(self) -> Optional[int]:
        """The model year entered in the dialog (None: blank)."""
        return self._year

    @property
    def entered_meter_now(self) -> Optional[float]:
        """The mileage or hours entered in the dialog (None: blank), for the caller to log on the asset."""
        return self._meter_now

    @property
    def entered_owner_profile_id(self) -> Optional[str]:
        """Who the asset belongs to (None: shared)."""
        return self.owner_combo.currentData()

    @property
    def entered_name(self) -> str:
        """The name entered in the dialog (kept when OK is pressed)."""
        return self._name

    @property
    def entered_category(self) -> str:
        """The category entered in the dialog (kept when OK is pressed)."""
        return self._category

    @property
    def entered_notes(self) -> str:
        """The notes entered in the dialog (kept when OK is pressed)."""
        return self._notes

    @property
    def entered_purchase_date(self) -> str:
        """The purchase date entered in the dialog (kept when OK is pressed)."""
        return self._purchase_date

    @property
    def entered_serial_number(self) -> str:
        """The serial number entered in the dialog (kept when OK is pressed)."""
        return self._serial_number

    @property
    def entered_manufacturer(self) -> str:
        """The manufacturer entered in the dialog (kept when OK is pressed)."""
        return self._manufacturer

    @property
    def entered_model(self) -> str:
        """The model entered in the dialog (kept when OK is pressed)."""
        return self._model

    @property
    def entered_purchase_price(self) -> float:
        """The purchase price entered in the dialog (kept when OK is pressed)."""
        return self._purchase_price

    @property
    def entered_warranty_until(self) -> str:
        """The warranty until entered in the dialog (kept when OK is pressed)."""
        return self._warranty_until
