#!/usr/bin/env python3
"""
ImageSuite Lite v1.0.0
Professional Image Editor & Optimizer

A PyQt5 + Pillow based desktop application for editing and optimizing images.
Supports loading, filtering, resizing, cropping, and saving images in
multiple formats with real-time brightness, contrast, and saturation adjustments.

Dependencies:
    - PyQt5 >= 5.15
    - Pillow >= 9.0
    - ReportLab >= 4.0 (for documentation generation)

Author: ImageSuite Team
License: MIT
"""

import sys
import os

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QFileDialog, QMessageBox,
    QStatusBar, QAction, QComboBox, QGroupBox, QGridLayout,
    QDialog, QDialogButtonBox, QCheckBox, QSpinBox, QFrame,
    QScrollArea, QSizePolicy, QRubberBand, QToolBar, QSplitter,
    QToolButton, QButtonGroup
)
from PyQt5.QtCore import Qt, QRect, QPoint, QSize, pyqtSignal, QTimer
from PyQt5.QtGui import (
    QPixmap, QImage, QPalette, QColor, QFont, QIcon,
    QPainter, QPen, QFontDatabase
)


# ---------------------------------------------------------------------------
# Constants & Style
# ---------------------------------------------------------------------------

COLOR_BG = "#1e1e24"
COLOR_COMPONENT = "#2a2a35"
COLOR_ACCENT = "#00adb5"
COLOR_TEXT = "#e8e8e8"
COLOR_TEXT_SECONDARY = "#a0a0b0"
COLOR_DANGER = "#e85d75"
COLOR_SUCCESS = "#5de8a0"

APP_STYLE = f"""
QMainWindow {{
    background-color: {COLOR_BG};
}}
QWidget {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    font-family: "Segoe UI", "Roboto", sans-serif;
    font-size: 13px;
}}
QGroupBox {{
    background-color: {COLOR_COMPONENT};
    border: 1px solid #3a3a48;
    border-radius: 8px;
    margin-top: 16px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
    color: {COLOR_ACCENT};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 10px;
    background-color: {COLOR_COMPONENT};
    border: 1px solid #3a3a48;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    color: {COLOR_ACCENT};
}}
QPushButton {{
    background-color: {COLOR_ACCENT};
    color: {COLOR_BG};
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
    font-size: 13px;
}}
QPushButton:hover {{
    background-color: #00c4cc;
}}
QPushButton:pressed {{
    background-color: #009a9e;
}}
QPushButton:disabled {{
    background-color: #3a3a48;
    color: #6a6a7a;
}}
QToolButton {{
    background-color: transparent;
    color: {COLOR_TEXT};
    border: 1px solid #3a3a48;
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 500;
}}
QToolButton:hover {{
    background-color: {COLOR_ACCENT};
    color: {COLOR_BG};
    border-color: {COLOR_ACCENT};
}}
QToolButton:checked {{
    background-color: {COLOR_ACCENT};
    color: {COLOR_BG};
}}
QSlider {{
    background: transparent;
}}
QSlider::groove:horizontal {{
    background: #3a3a48;
    height: 6px;
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    background: {COLOR_ACCENT};
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}}
QSlider::sub-page:horizontal {{
    background: {COLOR_ACCENT};
    border-radius: 3px;
}}
QComboBox {{
    background-color: {COLOR_COMPONENT};
    color: {COLOR_TEXT};
    border: 1px solid #3a3a48;
    border-radius: 6px;
    padding: 6px 12px;
    min-height: 20px;
}}
QComboBox:hover {{
    border-color: {COLOR_ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLOR_COMPONENT};
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_ACCENT};
    border: 1px solid #3a3a48;
    border-radius: 4px;
}}
QLabel {{
    background: transparent;
    color: {COLOR_TEXT};
}}
QStatusBar {{
    background-color: {COLOR_COMPONENT};
    color: {COLOR_TEXT_SECONDARY};
    border-top: 1px solid #3a3a48;
    font-size: 12px;
}}
QToolBar {{
    background-color: {COLOR_COMPONENT};
    border-bottom: 1px solid #3a3a48;
    spacing: 6px;
    padding: 4px 8px;
}}
QScrollArea {{
    border: none;
    background: transparent;
}}
QFrame#imageFrame {{
    background-color: {COLOR_BG};
    border: 2px dashed #3a3a48;
    border-radius: 8px;
}}
QSpinBox {{
    background-color: {COLOR_COMPONENT};
    color: {COLOR_TEXT};
    border: 1px solid #3a3a48;
    border-radius: 6px;
    padding: 4px 8px;
}}
QSpinBox:hover {{
    border-color: {COLOR_ACCENT};
}}
QCheckBox {{
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #3a3a48;
    background-color: {COLOR_COMPONENT};
}}
QCheckBox::indicator:checked {{
    background-color: {COLOR_ACCENT};
    border-color: {COLOR_ACCENT};
}}
"""


# ---------------------------------------------------------------------------
# Custom Widget: ImageLabel with Rubber Band Crop Support
# ---------------------------------------------------------------------------

class ImageLabel(QLabel):
    """Custom QLabel that supports rubber-band selection for cropping."""

    cropFinished = pyqtSignal(QRect)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rubber_band = QRubberBand(QRubberBand.Rectangle, self)
        self._origin = QPoint()
        self._crop_mode = False
        self._has_image = False
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(400, 300)
        self.setContextMenuPolicy(Qt.DefaultContextMenu)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet("background-color: #1e1e24; border: none;")

    def has_image(self):
        """Returns True if an image is currently displayed."""
        return self._has_image

    def set_crop_mode(self, active: bool):
        """Enable or disable crop selection mode."""
        self._crop_mode = active
        if not active:
            self._rubber_band.hide()
        self.setCursor(Qt.CrossCursor if active else Qt.ArrowCursor)

    def is_crop_mode(self) -> bool:
        """Returns True if crop mode is active."""
        return self._crop_mode

    def mousePressEvent(self, event):
        if self._crop_mode and event.button() == Qt.LeftButton and self._has_image:
            self._origin = event.pos()
            self._rubber_band.setGeometry(QRect(self._origin, QSize()))
            self._rubber_band.show()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._crop_mode and self._rubber_band.isVisible() and self._has_image:
            rect = QRect(self._origin, event.pos()).normalized()
            rect = rect.intersected(self.rect())
            if rect.width() > 0 and rect.height() > 0:
                self._rubber_band.setGeometry(rect)
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._crop_mode and event.button() == Qt.LeftButton and self._rubber_band.isVisible():
            rect = self._rubber_band.geometry()
            self._rubber_band.hide()
            self.set_crop_mode(False)
            if rect.width() > 10 and rect.height() > 10:
                self.cropFinished.emit(rect)
            return
        super().mouseReleaseEvent(event)


# ---------------------------------------------------------------------------
# Dialog: Resize Image
# ---------------------------------------------------------------------------

class ResizeDialog(QDialog):
    """Dialog for resizing the image with optional aspect-ratio lock."""

    def __init__(self, current_width: int, current_height: int, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Resize Image")
        self.setFixedSize(340, 220)
        self.setStyleSheet(APP_STYLE)

        self._orig_w = current_width
        self._orig_h = current_height
        self._ratio = current_width / max(current_height, 1)
        self._updating = False

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QHBoxLayout()

        # Width
        w_layout = QVBoxLayout()
        w_layout.addWidget(QLabel("Width (px):"))
        self._width_spin = QSpinBox()
        self._width_spin.setRange(1, 10000)
        self._width_spin.setValue(current_width)
        w_layout.addWidget(self._width_spin)
        form.addLayout(w_layout)

        form.addSpacing(12)

        # Height
        h_layout = QVBoxLayout()
        h_layout.addWidget(QLabel("Height (px):"))
        self._height_spin = QSpinBox()
        self._height_spin.setRange(1, 10000)
        self._height_spin.setValue(current_height)
        h_layout.addWidget(self._height_spin)
        form.addLayout(h_layout)

        layout.addLayout(form)

        # Maintain aspect ratio
        self._lock_cb = QCheckBox("Maintain aspect ratio")
        self._lock_cb.setChecked(True)
        layout.addWidget(self._lock_cb)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("Apply")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

        # Connections
        self._width_spin.valueChanged.connect(self._on_width_changed)
        self._height_spin.valueChanged.connect(self._on_height_changed)

    def _on_width_changed(self, value: int):
        if self._updating or not self._lock_cb.isChecked():
            return
        self._updating = True
        self._height_spin.setValue(int(value / self._ratio))
        self._updating = False

    def _on_height_changed(self, value: int):
        if self._updating or not self._lock_cb.isChecked():
            return
        self._updating = True
        self._width_spin.setValue(int(value * self._ratio))
        self._updating = False

    def get_size(self) -> tuple:
        """Returns (width, height) tuple from dialog values."""
        return (self._width_spin.value(), self._height_spin.value())


# ---------------------------------------------------------------------------
# Main Application Window
# ---------------------------------------------------------------------------

class MainWindow(QMainWindow):
    """Main application window for ImageSuite Lite."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ImageSuite Lite v1.0.0")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)

        # Image state
        self._original_image: Image.Image | None = None
        self._base_image: Image.Image | None = None
        self._display_pixmap: QPixmap | None = None
        self._current_filepath: str | None = None
        self._is_dirty: bool = False

        # Slider values (defaults = no adjustment)
        self._brightness_value: float = 1.0
        self._contrast_value: float = 1.0
        self._saturation_value: float = 1.0

        # Crop mapping
        self._pixmap_offset: QPoint = QPoint(0, 0)
        self._pixmap_display_size: QSize = QSize(0, 0)

        self._setup_ui()
        self._setup_connections()
        self._update_ui_state()

    # ------------------------------------------------------------------
    # UI Setup
    # ------------------------------------------------------------------

    def _setup_ui(self):
        """Build the complete user interface."""
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- Toolbar ---
        self._toolbar = QToolBar("Main Toolbar")
        self._toolbar.setMovable(False)
        self._toolbar.setIconSize(QSize(20, 20))
        self.addToolBar(Qt.TopToolBarArea, self._toolbar)

        self._action_open = QAction("Open", self)
        self._action_open.setShortcut("Ctrl+O")
        self._action_open.setToolTip("Open an image file (Ctrl+O)")
        self._toolbar.addAction(self._action_open)

        self._action_save = QAction("Save", self)
        self._action_save.setShortcut("Ctrl+S")
        self._action_save.setToolTip("Save image (Ctrl+S)")
        self._toolbar.addAction(self._action_save)

        self._action_save_as = QAction("Save As...", self)
        self._action_save_as.setShortcut("Ctrl+Shift+S")
        self._action_save_as.setToolTip("Save image to a new file")
        self._toolbar.addAction(self._action_save_as)

        self._toolbar.addSeparator()

        self._action_reset = QAction("Reset", self)
        self._action_reset.setShortcut("Ctrl+R")
        self._action_reset.setToolTip("Reset all edits (Ctrl+R)")
        self._toolbar.addAction(self._action_reset)

        # --- Content area (splitter) ---
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet(f"QSplitter::handle {{ background: #3a3a48; }}")
        main_layout.addWidget(splitter, 1)

        # ---- Left: Image Display ----
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setAlignment(Qt.AlignCenter)

        self._image_label = ImageLabel()
        self._image_label.setText("Drop an image or click Open to start")
        self._image_label.setStyleSheet("color: #6a6a7a; font-size: 16px;")
        scroll.setWidget(self._image_label)

        splitter.addWidget(scroll)

        # ---- Right: Controls Panel ----
        right_panel = QWidget()
        right_panel.setFixedWidth(300)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 12, 12, 12)
        right_layout.setSpacing(8)

        # --- Adjustments Group ---
        adj_group = QGroupBox("Adjustments")
        adj_form = QVBoxLayout(adj_group)
        adj_form.setSpacing(8)

        # Brightness
        brightness_header = QHBoxLayout()
        self._brightness_label = QLabel("Brightness")
        self._brightness_value_label = QLabel("0%")
        self._brightness_value_label.setFixedWidth(40)
        self._brightness_value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._brightness_value_label.setStyleSheet(f"color: {COLOR_ACCENT}; font-weight: 600;")
        brightness_header.addWidget(self._brightness_label)
        brightness_header.addStretch()
        brightness_header.addWidget(self._brightness_value_label)
        adj_form.addLayout(brightness_header)

        self._brightness_slider = QSlider(Qt.Horizontal)
        self._brightness_slider.setRange(-100, 100)
        self._brightness_slider.setValue(0)
        self._brightness_slider.setTickPosition(QSlider.TicksBelow)
        self._brightness_slider.setTickInterval(25)
        adj_form.addWidget(self._brightness_slider)

        # Contrast
        contrast_header = QHBoxLayout()
        self._contrast_label = QLabel("Contrast")
        self._contrast_value_label = QLabel("0%")
        self._contrast_value_label.setFixedWidth(40)
        self._contrast_value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._contrast_value_label.setStyleSheet(f"color: {COLOR_ACCENT}; font-weight: 600;")
        contrast_header.addWidget(self._contrast_label)
        contrast_header.addStretch()
        contrast_header.addWidget(self._contrast_value_label)
        adj_form.addLayout(contrast_header)

        self._contrast_slider = QSlider(Qt.Horizontal)
        self._contrast_slider.setRange(-100, 100)
        self._contrast_slider.setValue(0)
        self._contrast_slider.setTickPosition(QSlider.TicksBelow)
        self._contrast_slider.setTickInterval(25)
        adj_form.addWidget(self._contrast_slider)

        # Saturation
        saturation_header = QHBoxLayout()
        self._saturation_label = QLabel("Saturation")
        self._saturation_value_label = QLabel("0%")
        self._saturation_value_label.setFixedWidth(40)
        self._saturation_value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._saturation_value_label.setStyleSheet(f"color: {COLOR_ACCENT}; font-weight: 600;")
        saturation_header.addWidget(self._saturation_label)
        saturation_header.addStretch()
        saturation_header.addWidget(self._saturation_value_label)
        adj_form.addLayout(saturation_header)

        self._saturation_slider = QSlider(Qt.Horizontal)
        self._saturation_slider.setRange(-100, 100)
        self._saturation_slider.setValue(0)
        self._saturation_slider.setTickPosition(QSlider.TicksBelow)
        self._saturation_slider.setTickInterval(25)
        adj_form.addWidget(self._saturation_slider)

        right_layout.addWidget(adj_group)

        # --- Filters Group ---
        filter_group = QGroupBox("Filters")
        filter_grid = QGridLayout(filter_group)
        filter_grid.setSpacing(6)

        filter_buttons = [
            ("Blur", "blur"),
            ("Sharpen", "sharpen"),
            ("Edge Enhance", "edge"),
            ("Emboss", "emboss"),
            ("Smooth", "smooth"),
            ("Grayscale", "grayscale"),
            ("Invert", "invert"),
            ("Sepia", "sepia"),
        ]

        self._filter_group = QButtonGroup(self)
        self._filter_group.setExclusive(False)

        for idx, (label, filter_id) in enumerate(filter_buttons):
            btn = QToolButton()
            btn.setText(label)
            btn.setCheckable(True)
            btn.setToolTip(f"Apply {label} filter")
            btn.setProperty("filter_id", filter_id)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.setMinimumHeight(32)
            filter_grid.addWidget(btn, idx // 2, idx % 2)
            self._filter_group.addButton(btn)

        right_layout.addWidget(filter_group)

        # --- Transform Group ---
        xform_group = QGroupBox("Transform")
        xform_layout = QHBoxLayout(xform_group)
        xform_layout.setSpacing(6)

        self._btn_resize = QPushButton("Resize")
        self._btn_resize.setToolTip("Resize the image")
        xform_layout.addWidget(self._btn_resize)

        self._btn_crop = QPushButton("Crop")
        self._btn_crop.setToolTip("Crop the image (drag to select area)")
        self._btn_crop.setCheckable(True)
        xform_layout.addWidget(self._btn_crop)

        self._btn_rotate_left = QPushButton("Rotate L")
        self._btn_rotate_left.setToolTip("Rotate 90 degrees left")
        xform_layout.addWidget(self._btn_rotate_left)

        self._btn_rotate_right = QPushButton("Rotate R")
        self._btn_rotate_right.setToolTip("Rotate 90 degrees right")
        xform_layout.addWidget(self._btn_rotate_right)

        right_layout.addWidget(xform_group)

        # --- Save Options Group ---
        save_group = QGroupBox("Save Options")
        save_layout = QVBoxLayout(save_group)
        save_layout.setSpacing(8)

        fmt_layout = QHBoxLayout()
        fmt_layout.addWidget(QLabel("Format:"))
        self._format_combo = QComboBox()
        self._format_combo.addItems(["PNG", "JPEG", "BMP", "TIFF"])
        self._format_combo.setToolTip("Select output format")
        fmt_layout.addWidget(self._format_combo, 1)
        save_layout.addLayout(fmt_layout)

        qual_layout = QHBoxLayout()
        qual_layout.addWidget(QLabel("Quality:"))
        self._quality_label = QLabel("95%")
        self._quality_label.setFixedWidth(40)
        self._quality_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self._quality_label.setStyleSheet(f"color: {COLOR_ACCENT}; font-weight: 600;")
        qual_layout.addWidget(self._quality_label)
        save_layout.addLayout(qual_layout)

        self._quality_slider = QSlider(Qt.Horizontal)
        self._quality_slider.setRange(1, 100)
        self._quality_slider.setValue(95)
        self._quality_slider.setToolTip("JPEG/TIFF quality (higher = better quality, larger file)")
        save_layout.addWidget(self._quality_slider)

        self._btn_save = QPushButton("Save Image")
        self._btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLOR_SUCCESS};
                color: {COLOR_BG};
                font-size: 14px;
                padding: 10px;
                border-radius: 6px;
                font-weight: 700;
            }}
            QPushButton:hover {{ background-color: #4ad48a; }}
            QPushButton:disabled {{ background-color: #3a3a48; color: #6a6a7a; }}
        """)
        save_layout.addWidget(self._btn_save)

        right_layout.addWidget(save_group)
        right_layout.addStretch()

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)

        # --- Status Bar ---
        self._status_bar = QStatusBar()
        self.setStatusBar(self._status_bar)
        self._status_dimensions = QLabel("No image loaded")
        self._status_info = QLabel("Ready")
        self._status_bar.addWidget(self._status_dimensions, 1)
        self._status_bar.addPermanentWidget(self._status_info)

    def _setup_connections(self):
        """Connect signals to their handlers."""
        # Toolbar actions
        self._action_open.triggered.connect(self._on_open)
        self._action_save.triggered.connect(self._on_save)
        self._action_save_as.triggered.connect(self._on_save_as)
        self._action_reset.triggered.connect(self._on_reset)

        # Crop
        self._image_label.cropFinished.connect(self._on_crop_finished)

        # Sliders
        self._brightness_slider.valueChanged.connect(self._on_brightness_changed)
        self._contrast_slider.valueChanged.connect(self._on_contrast_changed)
        self._saturation_slider.valueChanged.connect(self._on_saturation_changed)
        self._quality_slider.valueChanged.connect(self._on_quality_changed)

        # Buttons
        self._btn_resize.clicked.connect(self._on_resize)
        self._btn_crop.toggled.connect(self._on_crop_toggled)
        self._btn_rotate_left.clicked.connect(lambda: self._on_rotate(-90))
        self._btn_rotate_right.clicked.connect(lambda: self._on_rotate(90))
        self._btn_save.clicked.connect(self._on_save)

        # Filter buttons
        self._filter_group.buttonClicked.connect(self._on_filter_clicked)

        # Format combo
        self._format_combo.currentTextChanged.connect(self._on_format_changed)

    # ------------------------------------------------------------------
    # Image Loading & Saving
    # ------------------------------------------------------------------

    def _on_open(self):
        """Open an image file via dialog."""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.gif *.webp);;All Files (*)"
        )
        if not filepath:
            return
        self._load_image(filepath)

    def _load_image(self, filepath: str):
        """Load an image from disk into the editor."""
        try:
            pil_img = Image.open(filepath).convert("RGBA")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to load image:\n{exc}")
            return

        self._original_image = pil_img
        self._base_image = pil_img.copy()
        self._current_filepath = filepath
        self._is_dirty = False

        # Reset sliders
        self._block_sliders(True)
        self._brightness_slider.setValue(0)
        self._contrast_slider.setValue(0)
        self._saturation_slider.setValue(0)
        self._brightness_value = 1.0
        self._contrast_value = 1.0
        self._saturation_value = 1.0
        self._block_sliders(False)

        # Reset crop button
        self._btn_crop.setChecked(False)

        # Update display
        self._refresh_display()
        self._update_ui_state()
        self._status_info.setText("Image loaded successfully")
        self._update_status_bar()

    def _on_save(self):
        """Save the current image (uses existing path or triggers Save As)."""
        if self._current_filepath:
            self._save_image(self._current_filepath)
        else:
            self._on_save_as()

    def _on_save_as(self):
        """Save image to a new file chosen via dialog."""
        selected_format = self._format_combo.currentText().lower()
        ext_map = {"png": "png", "jpeg": "jpg", "bmp": "bmp", "tiff": "tif"}
        ext = ext_map.get(selected_format, "png")

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Image As", f"image.{ext}",
            f"Images (*.{ext});;All Files (*)"
        )
        if not filepath:
            return
        self._save_image(filepath)

    def _save_image(self, filepath: str):
        """Save the current (adjusted) image to disk."""
        if self._base_image is None:
            return

        try:
            img_to_save = self._get_adjusted_image()

            # Determine format from extension or combo
            ext = os.path.splitext(filepath)[1].lower().replace(".", "")
            fmt = ext.upper() if ext else self._format_combo.currentText().upper()

            # Convert to RGB for JPEG (no alpha)
            save_kwargs = {}
            if fmt in ("JPG", "JPEG"):
                img_to_save = img_to_save.convert("RGB")
                save_kwargs["quality"] = self._quality_slider.value()
            elif fmt == "TIFF":
                save_kwargs["quality"] = self._quality_slider.value()
            elif fmt == "PNG":
                pass  # Preserve RGBA

            img_to_save.save(filepath, format=fmt, **save_kwargs)
            self._current_filepath = filepath
            self._is_dirty = False
            self._status_info.setText(f"Saved: {os.path.basename(filepath)}")
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", f"Failed to save image:\n{exc}")

    def _on_reset(self):
        """Reset the image to its original state."""
        if self._original_image is None:
            return
        if self._is_dirty:
            reply = QMessageBox.question(
                self, "Reset",
                "Reset all edits? Unsaved changes will be lost.",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return

        self._base_image = self._original_image.copy()
        self._is_dirty = False

        self._block_sliders(True)
        self._brightness_slider.setValue(0)
        self._contrast_slider.setValue(0)
        self._saturation_slider.setValue(0)
        self._brightness_value = 1.0
        self._contrast_value = 1.0
        self._saturation_value = 1.0
        self._block_sliders(False)

        # Uncheck all filter buttons
        for btn in self._filter_group.buttons():
            btn.setChecked(False)

        self._btn_crop.setChecked(False)
        self._refresh_display()
        self._update_ui_state()
        self._update_status_bar()
        self._status_info.setText("Image reset to original")

    # ------------------------------------------------------------------
    # Adjustments (Brightness, Contrast, Saturation)
    # ------------------------------------------------------------------

    def _block_sliders(self, block: bool):
        """Block or unblock slider signals to prevent feedback loops."""
        self._brightness_slider.blockSignals(block)
        self._contrast_slider.blockSignals(block)
        self._saturation_slider.blockSignals(block)

    def _on_brightness_changed(self, value: int):
        self._brightness_value = 1.0 + value / 100.0
        self._brightness_value_label.setText(f"{value:+.0f}%")
        self._refresh_display()

    def _on_contrast_changed(self, value: int):
        self._contrast_value = 1.0 + value / 100.0
        self._contrast_value_label.setText(f"{value:+.0f}%")
        self._refresh_display()

    def _on_saturation_changed(self, value: int):
        self._saturation_value = 1.0 + value / 100.0
        self._saturation_value_label.setText(f"{value:+.0f}%")
        self._refresh_display()

    def _on_quality_changed(self, value: int):
        self._quality_label.setText(f"{value}%")

    def _on_format_changed(self, fmt: str):
        """Enable/disable quality slider based on format."""
        is_lossy = fmt in ("JPEG", "TIFF")
        self._quality_slider.setEnabled(is_lossy)
        self._quality_label.setEnabled(is_lossy)

    # ------------------------------------------------------------------
    # Filters
    # ------------------------------------------------------------------

    def _on_filter_clicked(self, btn: QToolButton):
        """Apply the selected filter to the base image."""
        if self._base_image is None:
            btn.setChecked(False)
            return

        filter_id = btn.property("filter_id")
        try:
            self._base_image = self._apply_filter_to_image(self._base_image, filter_id)
            self._is_dirty = True
            self._refresh_display()
            self._update_status_bar()
            self._status_info.setText(f"Applied filter: {btn.text()}")
        except Exception as exc:
            QMessageBox.warning(self, "Filter Error", f"Failed to apply filter:\n{exc}")
        finally:
            btn.setChecked(False)

    @staticmethod
    def _apply_filter_to_image(img: Image.Image, filter_id: str) -> Image.Image:
        """Apply a named filter to a PIL Image and return the result."""
        filters = {
            "blur": ImageFilter.BLUR,
            "sharpen": ImageFilter.SHARPEN,
            "edge": ImageFilter.EDGE_ENHANCE,
            "emboss": ImageFilter.EMBOSS,
            "smooth": ImageFilter.SMOOTH,
        }
        if filter_id in filters:
            return img.filter(filters[filter_id])
        elif filter_id == "grayscale":
            gray = img.convert("L").convert("RGBA")
            return gray
        elif filter_id == "invert":
            if img.mode == "RGBA":
                r, g, b, a = img.split()
                rgb_img = Image.merge("RGB", (r, g, b))
                inverted = ImageOps.invert(rgb_img)
                r2, g2, b2 = inverted.split()
                return Image.merge("RGBA", (r2, g2, b2, a))
            return ImageOps.invert(img)
        elif filter_id == "sepia":
            return MainWindow._sepia_filter(img)
        return img

    @staticmethod
    def _sepia_filter(img: Image.Image) -> Image.Image:
        """Apply a sepia tone effect to the image."""
        if img.mode == "RGBA":
            rgb = img.convert("RGB")
            a = img.split()[3]
        else:
            rgb = img.convert("RGB")
            a = None

        w, h = rgb.size
        pixels = rgb.load()
        for y in range(h):
            for x in range(w):
                r, g, b = pixels[x, y]
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                pixels[x, y] = (min(tr, 255), min(tg, 255), min(tb, 255))

        if a:
            rgb.putalpha(a)
            return rgb
        return rgb

    # ------------------------------------------------------------------
    # Transformations (Resize, Crop, Rotate)
    # ------------------------------------------------------------------

    def _on_resize(self):
        """Open the resize dialog and apply the chosen dimensions."""
        if self._base_image is None:
            return

        w, h = self._base_image.size
        dialog = ResizeDialog(w, h, self)
        if dialog.exec() == QDialog.Accepted:
            new_w, new_h = dialog.get_size()
            try:
                self._base_image = self._base_image.resize(
                    (new_w, new_h), Image.LANCZOS
                )
                self._is_dirty = True
                self._refresh_display()
                self._update_status_bar()
                self._status_info.setText(f"Resized to {new_w}x{new_h}")
            except Exception as exc:
                QMessageBox.warning(self, "Resize Error", str(exc))

    def _on_crop_toggled(self, checked: bool):
        """Enable/disable crop mode on the image label."""
        if self._image_label.has_image():
            self._image_label.set_crop_mode(checked)
        else:
            self._btn_crop.setChecked(False)

    def _on_crop_finished(self, label_rect: QRect):
        """Crop the image to the selected region."""
        if self._base_image is None:
            return

        try:
            # Map label rect to image coordinates
            img_w, img_h = self._base_image.size
            disp_w = self._pixmap_display_size.width()
            disp_h = self._pixmap_display_size.height()

            if disp_w == 0 or disp_h == 0:
                return

            ox = self._pixmap_offset.x()
            oy = self._pixmap_offset.y()

            # Remove offset to get pixmap coords
            px = label_rect.x() - ox
            py = label_rect.y() - oy
            pw = label_rect.width()
            ph = label_rect.height()

            # Clamp to pixmap bounds
            px = max(0, px)
            py = max(0, py)
            pw = min(pw, disp_w - px)
            ph = min(ph, disp_h - py)

            if pw <= 0 or ph <= 0:
                return

            # Scale to original image coords
            scale_x = img_w / disp_w
            scale_y = img_h / disp_h
            crop_x = int(px * scale_x)
            crop_y = int(py * scale_y)
            crop_w = int(pw * scale_x)
            crop_h = int(ph * scale_y)

            self._base_image = self._base_image.crop(
                (crop_x, crop_y, crop_x + crop_w, crop_y + crop_h)
            )
            self._is_dirty = True
            self._refresh_display()
            self._update_status_bar()
            self._status_info.setText(f"Cropped to {crop_w}x{crop_h}")
        except Exception as exc:
            QMessageBox.warning(self, "Crop Error", str(exc))

    def _on_rotate(self, angle: int):
        """Rotate the base image by the given angle (degrees)."""
        if self._base_image is None:
            return
        try:
            self._base_image = self._base_image.rotate(angle, expand=True, resample=Image.BICUBIC)
            self._is_dirty = True
            self._refresh_display()
            self._update_status_bar()
            self._status_info.setText(f"Rotated {angle} degrees")
        except Exception as exc:
            QMessageBox.warning(self, "Rotate Error", str(exc))

    # ------------------------------------------------------------------
    # Image Processing Pipeline
    # ------------------------------------------------------------------

    def _get_adjusted_image(self) -> Image.Image:
        """Apply brightness, contrast, and saturation to the base image."""
        if self._base_image is None:
            return None

        img = self._base_image.copy()

        if abs(self._brightness_value - 1.0) > 0.005:
            img = ImageEnhance.Brightness(img).enhance(self._brightness_value)
        if abs(self._contrast_value - 1.0) > 0.005:
            img = ImageEnhance.Contrast(img).enhance(self._contrast_value)
        if abs(self._saturation_value - 1.0) > 0.005:
            img = ImageEnhance.Color(img).enhance(self._saturation_value)

        return img

    def _refresh_display(self):
        """Refresh the image displayed in the label."""
        adjusted = self._get_adjusted_image()
        if adjusted is None:
            return

        pixmap = self._pil_to_pixmap(adjusted)

        # Scale to fit label while maintaining aspect ratio
        label_size = self._image_label.size()
        scaled = pixmap.scaled(
            label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        self._display_pixmap = pixmap
        self._image_label.setPixmap(scaled)
        self._image_label._has_image = True

        # Save display size and offset for crop coordinate mapping
        self._pixmap_display_size = scaled.size()
        ox = (label_size.width() - scaled.width()) // 2
        oy = (label_size.height() - scaled.height()) // 2
        self._pixmap_offset = QPoint(max(0, ox), max(0, oy))

    # ------------------------------------------------------------------
    # PIL <-> Qt Conversion
    # ------------------------------------------------------------------

    @staticmethod
    def _pil_to_pixmap(pil_img: Image.Image) -> QPixmap:
        """Convert a PIL Image to a Qt QPixmap, preserving RGBA."""
        if pil_img.mode == "RGBA":
            data = pil_img.tobytes("raw", "RGBA")
            qimage = QImage(data, pil_img.width, pil_img.height,
                            pil_img.width * 4, QImage.Format_RGBA8888)
        else:
            rgb_img = pil_img.convert("RGB")
            data = rgb_img.tobytes("raw", "RGB")
            qimage = QImage(data, rgb_img.width, rgb_img.height,
                            rgb_img.width * 3, QImage.Format_RGB888)

        return QPixmap.fromImage(qimage)

    @staticmethod
    def _pixmap_to_pil(pixmap: QPixmap) -> Image.Image:
        """Convert a Qt QPixmap to a PIL Image."""
        qimage = pixmap.toImage()
        w, h = qimage.width(), qimage.height()

        if qimage.format() in (QImage.Format_RGBA8888, QImage.Format_ARGB32):
            bits = qimage.bits()
            bits.setsize(qimage.byteCount())
            return Image.frombytes("RGBA", (w, h), bits, "raw", "RGBA", 0, 1)
        else:
            bits = qimage.bits()
            bits.setsize(qimage.byteCount())
            return Image.frombytes("RGB", (w, h), bits, "raw", "RGB", 0, 1)

    # ------------------------------------------------------------------
    # UI State Management
    # ------------------------------------------------------------------

    def _update_ui_state(self):
        """Enable/disable controls based on whether an image is loaded."""
        has_image = self._base_image is not None
        self._action_save.setEnabled(has_image)
        self._action_save_as.setEnabled(has_image)
        self._action_reset.setEnabled(has_image)
        self._btn_resize.setEnabled(has_image)
        self._btn_crop.setEnabled(has_image)
        self._btn_rotate_left.setEnabled(has_image)
        self._btn_rotate_right.setEnabled(has_image)
        self._btn_save.setEnabled(has_image)
        self._brightness_slider.setEnabled(has_image)
        self._contrast_slider.setEnabled(has_image)
        self._saturation_slider.setEnabled(has_image)
        self._quality_slider.setEnabled(has_image)
        self._format_combo.setEnabled(has_image)

        for btn in self._filter_group.buttons():
            btn.setEnabled(has_image)

    def _update_status_bar(self):
        """Update the status bar with image dimensions and info."""
        if self._base_image is not None:
            w, h = self._base_image.size
            filename = os.path.basename(self._current_filepath) if self._current_filepath else "Untitled"
            self._status_dimensions.setText(f"{filename}  |  {w} × {h} px")
        else:
            self._status_dimensions.setText("No image loaded")

    # ------------------------------------------------------------------
    # Event Overrides
    # ------------------------------------------------------------------

    def closeEvent(self, event):
        """Prompt the user before closing if there are unsaved changes."""
        if self._is_dirty:
            reply = QMessageBox.question(
                self, "Unsaved Changes",
                "You have unsaved changes. Exit anyway?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                event.ignore()
                return
        event.accept()

    def resizeEvent(self, event):
        """Re-scale the displayed image when the window is resized."""
        super().resizeEvent(event)
        if self._base_image is not None:
            self._refresh_display()


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main():
    """Application entry point."""
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLE)

    # Set dark palette for Fusion style
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(COLOR_BG))
    palette.setColor(QPalette.WindowText, QColor(COLOR_TEXT))
    palette.setColor(QPalette.Base, QColor(COLOR_COMPONENT))
    palette.setColor(QPalette.AlternateBase, QColor("#3a3a48"))
    palette.setColor(QPalette.ToolTipBase, QColor(COLOR_COMPONENT))
    palette.setColor(QPalette.ToolTipText, QColor(COLOR_TEXT))
    palette.setColor(QPalette.Text, QColor(COLOR_TEXT))
    palette.setColor(QPalette.Button, QColor(COLOR_COMPONENT))
    palette.setColor(QPalette.ButtonText, QColor(COLOR_TEXT))
    palette.setColor(QPalette.BrightText, QColor(COLOR_ACCENT))
    palette.setColor(QPalette.Highlight, QColor(COLOR_ACCENT))
    palette.setColor(QPalette.HighlightedText, QColor(COLOR_BG))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor("#6a6a7a"))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor("#6a6a7a"))
    app.setPalette(palette)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
