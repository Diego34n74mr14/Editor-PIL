#!/usr/bin/env python3
"""
Documentation Generator for ImageSuite Lite v1.0.0
Generates a professional PDF document (documentacion_app.pdf) containing
user guide and technical documentation for the ImageSuite Lite application.

Uses ReportLab for PDF generation with custom page numbering.

Dependencies:
    - ReportLab >= 4.0

Usage:
    python generate_pdf.py
"""

import os
import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Frame, PageTemplate, BaseDocTemplate, Image
)
from reportlab.pdfgen import canvas
from reportlab.lib import colors


# ---------------------------------------------------------------------------
# Color Palette (consistent with app)
# ---------------------------------------------------------------------------

COLOR_PRIMARY = HexColor("#00adb5")
COLOR_DARK = HexColor("#1e1e24")
COLOR_COMPONENT = HexColor("#2a2a35")
COLOR_TEXT = HexColor("#333333")
COLOR_TEXT_LIGHT = HexColor("#666666")
COLOR_BG_LIGHT = HexColor("#f5f5f8")
COLOR_WHITE = white
COLOR_ACCENT_LIGHT = HexColor("#e0f7f8")


# ---------------------------------------------------------------------------
# Page Numbered Canvas
# ---------------------------------------------------------------------------

class NumberedCanvas(canvas.Canvas):
    """Custom canvas that adds 'Page X of Y' footer to each page."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        super().showPage()

    def save(self):
        page_count = self.getPageNumber()
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(page_count)
            super().showPage()
        super().save()

    def _draw_footer(self, total_pages):
        """Draw footer with page number on every page except the cover."""
        page_num = self._pageNumber
        if page_num == 1:
            return  # Skip cover page

        self.saveState()
        self.setStrokeColor(COLOR_PRIMARY)
        self.setLineWidth(0.5)
        self.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)

        self.setFont("Helvetica", 8)
        self.setFillColor(COLOR_TEXT_LIGHT)
        text = f"ImageSuite Lite v1.0.0  |  Page {page_num} of {total_pages}"
        self.drawCentredString(A4[0] / 2, 1.0 * cm, text)

        self.setFillColor(COLOR_PRIMARY)
        self.setFont("Helvetica", 7)
        self.drawRightString(A4[0] - 2 * cm, 1.0 * cm, "Confidential")
        self.restoreState()


# ---------------------------------------------------------------------------
# PDF Document Generator
# ---------------------------------------------------------------------------

class PDFGenerator:
    """Generates the complete documentation PDF for ImageSuite Lite."""

    def __init__(self, output_path: str = "documentacion_app.pdf"):
        self.output_path = output_path
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.story = []

    def _setup_custom_styles(self):
        """Define custom paragraph styles for the document."""
        self.styles.add(ParagraphStyle(
            "CoverTitle",
            parent=self.styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=32,
            textColor=COLOR_PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            "CoverSubtitle",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=16,
            textColor=COLOR_DARK,
            alignment=TA_CENTER,
            spaceAfter=4,
        ))
        self.styles.add(ParagraphStyle(
            "CoverInfo",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=11,
            textColor=COLOR_TEXT_LIGHT,
            alignment=TA_CENTER,
            spaceAfter=2,
        ))
        self.styles.add(ParagraphStyle(
            "SectionTitle",
            parent=self.styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=COLOR_PRIMARY,
            spaceBefore=20,
            spaceAfter=12,
            borderWidth=0,
            borderColor=COLOR_PRIMARY,
            borderPadding=0,
        ))
        self.styles.add(ParagraphStyle(
            "SubSectionTitle",
            parent=self.styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=16,
            textColor=COLOR_DARK,
            spaceBefore=16,
            spaceAfter=8,
        ))
        self.styles.add(ParagraphStyle(
            "SubSubSectionTitle",
            parent=self.styles["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=HexColor("#444444"),
            spaceBefore=10,
            spaceAfter=6,
        ))
        self.styles.add(ParagraphStyle(
            "BodyTextCustom",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=COLOR_TEXT,
            alignment=TA_JUSTIFY,
            leading=15,
            spaceAfter=6,
        ))
        self.styles.add(ParagraphStyle(
            "BulletItem",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            textColor=COLOR_TEXT,
            leftIndent=20,
            bulletIndent=8,
            leading=16,
            spaceAfter=3,
        ))
        self.styles.add(ParagraphStyle(
            "StepLabel",
            parent=self.styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=COLOR_PRIMARY,
            spaceBefore=8,
            spaceAfter=4,
        ))
        self.styles.add(ParagraphStyle(
            "TOCEntry",
            parent=self.styles["Normal"],
            fontName="Helvetica",
            fontSize=11,
            textColor=COLOR_TEXT,
            leftIndent=10,
            spaceAfter=6,
        ))
        self.styles.add(ParagraphStyle(
            "Caption",
            parent=self.styles["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=9,
            textColor=COLOR_TEXT_LIGHT,
            alignment=TA_CENTER,
            spaceBefore=4,
            spaceAfter=10,
        ))

    # ------------------------------------------------------------------
    # Building Blocks
    # ------------------------------------------------------------------

    def _add_spacer(self, height: float = 0.5):
        self.story.append(Spacer(1, height * cm))

    def _add_section_title(self, title: str):
        self.story.append(Paragraph(title, self.styles["SectionTitle"]))
        self._add_underline()

    def _add_underline(self):
        """Add a thin decorative line below section titles."""
        data = [[""]]
        t = Table(data, colWidths=[16 * cm])
        t.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -1), 1.5, COLOR_PRIMARY),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        self.story.append(t)

    def _add_body(self, text: str):
        self.story.append(Paragraph(text, self.styles["BodyTextCustom"]))

    def _add_bullet(self, text: str):
        self.story.append(Paragraph(f"<bullet>&bull;</bullet> {text}", self.styles["BulletItem"]))

    def _add_step(self, number: int, title: str, description: str):
        """Add a step with number, title, and description."""
        self._add_body(f"<b>Step {number}:</b> {title}")
        self.story.append(Paragraph(description, self.styles["BodyTextCustom"]))

    def _add_code_block(self, code: str):
        """Add a code block styled as a monospace table cell."""
        lines = code.strip().split("\n")
        max_len = max(len(l) for l in lines) if lines else 10
        col_w = max(max_len * 0.13 * cm, 5 * cm)

        style = ParagraphStyle(
            "CodeStyle",
            parent=self.styles["Normal"],
            fontName="Courier",
            fontSize=8,
            textColor=COLOR_DARK,
            leading=12,
        )

        data = [[Paragraph(line, style)] for line in lines]
        t = Table(data, colWidths=[col_w])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)

    def _add_info_table(self, data_rows: list):
        """Add a styled two-column info table."""
        styled_data = [[Paragraph(cell, self.styles["BodyTextCustom"])
                        if not cell.startswith("<b>") else Paragraph(cell, ParagraphStyle(
                            "TableCellBold", parent=self.styles["BodyTextCustom"],
                            fontName="Helvetica-Bold"))
                        for cell in row] for row in data_rows]

        col_widths = [4.5 * cm, 11 * cm]
        t = Table(styled_data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_WHITE),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#dddddd")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (0, -1), COLOR_ACCENT_LIGHT),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)

    # ------------------------------------------------------------------
    # Document Sections
    # ------------------------------------------------------------------

    def build_cover_page(self):
        """Build the title/cover page."""
        self._add_spacer(4)
        self.story.append(Paragraph("ImageSuite Lite", self.styles["CoverTitle"]))
        self.story.append(Paragraph("Professional Image Editor &amp; Optimizer", self.styles["CoverSubtitle"]))
        self._add_spacer(0.5)

        # Decorative line
        data = [[""]]
        t = Table(data, colWidths=[8 * cm])
        t.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, -1), 2, COLOR_PRIMARY),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        self.story.append(t)
        self._add_spacer(1.5)

        self.story.append(Paragraph("Version 1.0.0", self.styles["CoverInfo"]))
        self._add_spacer(0.3)
        self.story.append(Paragraph("Documentation &amp; User Guide", self.styles["CoverInfo"]))
        self._add_spacer(2)

        today = datetime.date.today()
        self.story.append(Paragraph(f"Date: {today.strftime('%B %d, %Y')}", self.styles["CoverInfo"]))
        self.story.append(Paragraph("Author: ImageSuite Team", self.styles["CoverInfo"]))
        self.story.append(Paragraph("License: MIT", self.styles["CoverInfo"]))
        self._add_spacer(3)

        # Tech stack note
        self.story.append(Paragraph(
            "<i>Built with PyQt5, Pillow, and ReportLab</i>",
            ParagraphStyle(
                "TechStack", parent=self.styles["CoverInfo"],
                fontSize=9, textColor=COLOR_TEXT_LIGHT,
            )
        ))

        self.story.append(PageBreak())

    def build_table_of_contents(self):
        """Build the table of contents page."""
        self._add_section_title("Table of Contents")
        self._add_spacer(0.5)

        toc_items = [
            ("1.", "Introduction", "Purpose and overview of ImageSuite Lite"),
            ("2.", "System Requirements", "Hardware and software prerequisites"),
            ("3.", "Installation", "Step-by-step installation guide"),
            ("4.", "User Guide", "Complete walkthrough of the application"),
            ("4.1", "Loading an Image", "How to open image files"),
            ("4.2", "Adjusting Brightness, Contrast, and Saturation", "Using the slider controls"),
            ("4.3", "Applying Filters", "Using built-in image filters"),
            ("4.4", "Resizing Images", "Changing image dimensions"),
            ("4.5", "Cropping Images", "Selecting and cropping regions"),
            ("4.6", "Rotating Images", "Rotating the canvas"),
            ("4.7", "Saving Images", "Exporting in different formats"),
            ("5.", "Technical Documentation", "Code architecture and API details"),
            ("5.1", "System Architecture", "High-level design overview"),
            ("5.2", "MainWindow Class", "Core application class documentation"),
            ("5.3", "Image Processing Pipeline", "How filters and adjustments work"),
            ("5.4", "PIL / Qt Interoperability", "Image format conversion details"),
            ("6.", "Version History", "Changelog and release notes"),
        ]

        for num, title, desc in toc_items:
            indent = 16 if "." in num and not num.endswith(".") else 4
            style = ParagraphStyle(
                "TOCLine", parent=self.styles["TOCEntry"],
                leftIndent=indent,
            )
            text = f"<b>{num}</b>  {title}"
            self.story.append(Paragraph(text, style))

        self.story.append(PageBreak())

    def build_introduction(self):
        """Build the introduction section."""
        self._add_section_title("1. Introduction")
        self._add_body(
            "ImageSuite Lite is a professional-grade desktop image editing and optimization "
            "application built with Python. It provides a modern, dark-themed graphical interface "
            "that allows users to load images, apply real-time brightness, contrast, and saturation "
            "adjustments, use built-in artistic filters, resize, crop, rotate, and save images in "
            "multiple popular formats including PNG, JPEG, BMP, and TIFF."
        )
        self._add_body(
            "The application leverages the power of <b>Pillow (PIL)</b> for high-performance image "
            "processing and <b>PyQt5</b> for a responsive, native-feeling graphical user interface. "
            "The result is a lightweight yet powerful tool suitable for photographers, designers, "
            "and developers who need quick image editing capabilities without the overhead of "
            "full-featured professional suites."
        )

        self._add_subsection("Key Features")
        self._add_bullet("Load images in multiple formats: PNG, JPEG, BMP, TIFF, GIF, WEBP")
        self._add_bullet("Real-time brightness, contrast, and saturation adjustments")
        self._add_bullet("Built-in filters: Blur, Sharpen, Edge Enhance, Emboss, Smooth, Grayscale, Invert, Sepia")
        self._add_bullet("Resize with optional aspect ratio lock")
        self._add_bullet("Interactive crop tool with rubber-band selection")
        self._add_bullet("90-degree rotation (left and right)")
        self._add_bullet("Save in PNG, JPEG, BMP, and TIFF formats with configurable quality")
        self._add_bullet("Professional dark-mode user interface")
        self._add_bullet("Unsaved changes warning on close")

        self.story.append(PageBreak())

    def _add_subsection(self, title: str):
        self.story.append(Paragraph(title, self.styles["SubSectionTitle"]))

    def _add_subsubsection(self, title: str):
        self.story.append(Paragraph(title, self.styles["SubSubSectionTitle"]))

    def build_system_requirements(self):
        """Build the system requirements section."""
        self._add_section_title("2. System Requirements")
        self._add_body(
            "The following hardware and software requirements are necessary to run ImageSuite Lite."
        )

        self._add_subsection("Hardware Requirements")
        self._add_info_table([
            ["<b>Component</b>", "<b>Minimum</b>"],
            ["Processor", "1.5 GHz dual-core"],
            ["RAM", "2 GB"],
            ["Disk Space", "100 MB for application + dependencies"],
            ["Display", "1280 x 720 resolution or higher"],
            ["Graphics", "Any GPU with OpenGL 2.0 support"],
        ])

        self._add_subsection("Software Requirements")
        self._add_info_table([
            ["<b>Component</b>", "<b>Required Version</b>"],
            ["Operating System", "Windows 10+, macOS 11+, or Linux (X11/Wayland)"],
            ["Python", "3.9 or higher"],
            ["PyQt5", "5.15 or higher"],
            ["Pillow", "9.0 or higher"],
            ["ReportLab", "4.0 or higher (documentation only)"],
        ])

        self.story.append(PageBreak())

    def build_installation(self):
        """Build the installation guide section."""
        self._add_section_title("3. Installation")

        self._add_subsection("Step 1: Clone or Download the Project")
        self._add_body(
            "Obtain the source files (<b>main.py</b> and <b>generate_pdf.py</b>) by downloading "
            "them from the project repository or copying them into your working directory."
        )

        self._add_subsection("Step 2: Install Dependencies")
        self._add_body(
            "Open a terminal and run the following command to install all required packages:"
        )
        self._add_code_block("pip install PyQt5 Pillow reportlab")

        self._add_body("If you are using a virtual environment, activate it first:")

        self._add_code_block(
            "# Windows\n"
            "python -m venv venv\n"
            "venv\\Scripts\\activate\n"
            "pip install PyQt5 Pillow reportlab\n\n"
            "# macOS / Linux\n"
            "python3 -m venv venv\n"
            "source venv/bin/activate\n"
            "pip install PyQt5 Pillow reportlab"
        )

        self._add_subsection("Step 3: Run the Application")
        self._add_body("Launch the image editor with:")
        self._add_code_block("python main.py")

        self._add_subsection("Step 4: Generate Documentation (Optional)")
        self._add_body("To generate this PDF document, run:")
        self._add_code_block("python generate_pdf.py")

        self.story.append(PageBreak())

    def build_user_guide(self):
        """Build the complete user guide section."""
        self._add_section_title("4. User Guide")
        self._add_body(
            "This section provides a comprehensive walkthrough of all features available "
            "in ImageSuite Lite. Follow the steps below to get the most out of the application."
        )

        # 4.1 Loading
        self._add_subsection("4.1 Loading an Image")
        self._add_body(
            "To begin editing, you must first load an image into the application."
        )
        self._add_step(1, "Open the File",
                       "Click the <b>Open</b> button in the toolbar at the top of the window, "
                       "or press <b>Ctrl+O</b> on your keyboard.")
        self._add_step(2, "Select an Image",
                       "In the file dialog that appears, navigate to the image you want to edit. "
                       "Supported formats include PNG, JPEG, BMP, TIFF, GIF, and WEBP.")
        self._add_step(3, "Confirm Selection",
                       "Click <b>Open</b> to load the image. The image will appear in the central "
                       "viewing area, and the status bar at the bottom will display its filename "
                       "and dimensions (width x height in pixels).")

        # 4.2 Adjustments
        self._add_subsection("4.2 Adjusting Brightness, Contrast, and Saturation")
        self._add_body(
            "The <b>Adjustments</b> panel on the right side contains three sliders that control "
            "brightness, contrast, and saturation in real time."
        )
        self._add_step(1, "Brightness",
                       "Drag the <b>Brightness</b> slider to the right to brighten the image, "
                       "or to the left to darken it. The percentage value next to the label "
                       "indicates the adjustment level (0% = original).")
        self._add_step(2, "Contrast",
                       "Use the <b>Contrast</b> slider to increase or decrease the difference "
                       "between light and dark areas of the image.")
        self._add_step(3, "Saturation",
                       "The <b>Saturation</b> slider controls color intensity. Drag right for "
                       "more vivid colors, or left to desaturate toward grayscale.")
        self._add_body(
            "<b>Tip:</b> All adjustments are applied in real time. The preview updates "
            "automatically as you move each slider."
        )

        # 4.3 Filters
        self._add_subsection("4.3 Applying Filters")
        self._add_body(
            "ImageSuite Lite includes eight built-in filters grouped under the <b>Filters</b> panel."
        )
        filters_table = [
            ["<b>Filter</b>", "<b>Effect</b>"],
            ["Blur", "Softens the image by averaging neighboring pixels"],
            ["Sharpen", "Enhances edges and fine details"],
            ["Edge Enhance", "Highlights edges with increased contrast"],
            ["Emboss", "Creates a 3D embossed/raised effect"],
            ["Smooth", "Lightly blurs to reduce noise and detail"],
            ["Grayscale", "Converts the image to black and white"],
            ["Invert", "Inverts all colors (creates a negative)"],

            ["Sepia", "Applies a warm brownish retro tone"],
        ]
        t = Table(filters_table, colWidths=[4 * cm, 11.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 1), (-1, -1), COLOR_WHITE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)
        self.story.append(Paragraph("Table 1: Available filters and their effects.", self.styles["Caption"]))

        self._add_body(
            "To apply a filter, simply click its button in the Filters panel. The effect is "
            "applied immediately to the current image. You can apply multiple filters in sequence, "
            "and each one builds on the previous result."
        )

        # 4.4 Resize
        self._add_subsection("4.4 Resizing Images")
        self._add_body(
            "The <b>Resize</b> button opens a dialog where you can specify new dimensions for the image."
        )
        self._add_step(1, "Click Resize",
                       "Press the <b>Resize</b> button in the Transform section of the right panel.")
        self._add_step(2, "Enter Dimensions",
                       "In the dialog, enter the desired <b>Width</b> and <b>Height</b> in pixels. "
                       "The <b>Maintain aspect ratio</b> checkbox is enabled by default, so changing "
                       "one dimension automatically adjusts the other.")
        self._add_step(3, "Apply",
                       "Click <b>Apply</b> to resize the image. The display updates with the new dimensions.")
        self._add_body(
            "<b>Note:</b> Resizing uses high-quality <b>LANCZOS</b> resampling to preserve image quality."
        )

        # 4.5 Crop
        self._add_subsection("4.5 Cropping Images")
        self._add_body(
            "ImageSuite Lite provides an interactive crop tool using a rubber-band selector."
        )
        self._add_step(1, "Enable Crop Mode",
                       "Click the <b>Crop</b> button in the Transform panel. The button will stay "
                       "pressed and the cursor will change to a crosshair.")
        self._add_step(2, "Select Region",
                       "Click and drag on the image to draw a rectangle around the area you want "
                       "to keep. A shaded selection rectangle will appear.")
        self._add_step(3, "Confirm Crop",
                       "Release the mouse button. The image is immediately cropped to the selected "
                       "region. If the selection is too small (less than 10x10 pixels), it will be ignored.")
        self._add_body(
            "<b>Tip:</b> Press the Crop button again or right-click to cancel crop mode without "
            "making a selection."
        )

        # 4.6 Rotate
        self._add_subsection("4.6 Rotating Images")
        self._add_body(
            "Two rotation buttons are available in the Transform panel:"
        )
        self._add_bullet("<b>Rotate L</b> - Rotates the image 90 degrees counter-clockwise (left).")
        self._add_bullet("<b>Rotate R</b> - Rotates the image 90 degrees clockwise (right).")
        self._add_body(
            "Each rotation expands the canvas to fit the new orientation and uses bicubic "
            "resampling for smooth results."
        )

        # 4.7 Save
        self._add_subsection("4.7 Saving Images")
        self._add_body(
            "When you are satisfied with your edits, you can save the result in several formats."
        )
        self._add_step(1, "Select Format",
                       "In the <b>Save Options</b> panel, choose the desired output format "
                       "(PNG, JPEG, BMP, or TIFF) from the dropdown menu.")
        self._add_step(2, "Adjust Quality",
                       "For JPEG and TIFF formats, use the <b>Quality</b> slider to control "
                       "the compression level. Higher values produce better quality but larger "
                       "file sizes. PNG and BMP are lossless, so the quality slider is disabled.")
        self._add_step(3, "Save",
                       "Click the <b>Save Image</b> button, or use <b>Ctrl+S</b> to save. "
                       "If you are saving for the first time, a dialog will ask you to choose "
                       "a file name and location. Use <b>Ctrl+Shift+S</b> for Save As at any time.")
        self._add_body(
            "<b>Tip:</b> PNG format is recommended when you need to preserve transparency "
            "(alpha channel). JPEG is best for photographs where smaller file size is important."
        )

        self._add_subsection("Resetting Edits")
        self._add_body(
            "To discard all changes and return to the original image, click the <b>Reset</b> "
            "button in the toolbar or press <b>Ctrl+R</b>. If there are unsaved changes, a "
            "confirmation dialog will appear."
        )

        self.story.append(PageBreak())

    def build_technical_documentation(self):
        """Build the technical documentation section."""
        self._add_section_title("5. Technical Documentation")
        self._add_body(
            "This section provides an in-depth look at the software architecture, class design, "
            "and key implementation details of ImageSuite Lite."
        )

        # 5.1 Architecture
        self._add_subsection("5.1 System Architecture")
        self._add_body(
            "ImageSuite Lite follows a <b>Model-View-Controller (MVC)</b>-like architecture "
            "implemented within the PyQt5 framework. The application is structured as follows:"
        )
        arch_table = [
            ["<b>Layer</b>", "<b>Component</b>", "<b>Responsibility</b>"],
            ["View", "MainWindow + QWidgets", "UI layout, styling, and user interaction"],
            ["Controller", "MainWindow event handlers", "Signal/slot connections and orchestration"],
            ["Model", "PIL Image objects", "Image data and processing logic"],
            ["Conversion", "_pil_to_pixmap / _pixmap_to_pil", "Interoperability between PIL and Qt"],
        ]
        t = Table(arch_table, colWidths=[2.5 * cm, 4 * cm, 9 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)
        self.story.append(Paragraph("Table 2: Architectural layers of ImageSuite Lite.", self.styles["Caption"]))

        self._add_body(
            "The entry point is the <b>main()</b> function, which initializes a <b>QApplication</b> "
            "with a Fusion dark theme, applies the custom stylesheet, and creates an instance of "
            "<b>MainWindow</b>. The application enters PyQt5's event loop via <b>app.exec_()</b>."
        )

        # 5.2 MainWindow
        self._add_subsection("5.2 MainWindow Class")
        self._add_body(
            "The <b>MainWindow</b> class (inherits <b>QMainWindow</b>) is the central class of the "
            "application. It manages all UI components, image state, and user interactions."
        )

        self._add_subsubsection("Key Attributes")
        attr_table = [
            ["<b>Attribute</b>", "<b>Type</b>", "<b>Purpose</b>"],
            ["_original_image", "PIL.Image", "Unmodified copy of the loaded image"],
            ["_base_image", "PIL.Image", "Current image with filters/crop/resize applied"],
            ["_brightness_value", "float", "Current brightness multiplier (0.0 to 2.0)"],
            ["_contrast_value", "float", "Current contrast multiplier (0.0 to 2.0)"],
            ["_saturation_value", "float", "Current saturation multiplier (0.0 to 2.0)"],
            ["_current_filepath", "str | None", "Path of the currently loaded/saved file"],
            ["_is_dirty", "bool", "Flag indicating unsaved changes"],
        ]
        t = Table(attr_table, colWidths=[3.5 * cm, 2.5 * cm, 9.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 1), (-1, -1), COLOR_WHITE),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)
        self.story.append(Paragraph("Table 3: Key attributes of the MainWindow class.", self.styles["Caption"]))

        self._add_subsubsection("Key Methods")
        method_table = [
            ["<b>Method</b>", "<b>Description</b>"],
            ["_setup_ui()", "Builds all UI components: toolbar, splitter, image label, "
             "right panel with groups, and status bar"],
            ["_setup_connections()", "Connects all signals (sliders, buttons, actions) to "
             "their respective handler methods"],
            ["_load_image(path)", "Opens an image file with PIL, stores original and base "
             "copies, resets adjustments, and refreshes the display"],
            ["_save_image(path)", "Applies current adjustments via _get_adjusted_image(), "
             "converts to the target format, and writes to disk"],
            ["_on_reset()", "Restores _base_image from _original_image and clears all adjustments"],
            ["_get_adjusted_image()", "Returns a copy of _base_image with brightness, contrast, "
             "and saturation applied via PIL's ImageEnhance"],
            ["_refresh_display()", "Converts the adjusted PIL image to QPixmap, scales it to "
             "fit the label while preserving aspect ratio, and updates the display"],
            ["_apply_filter_to_image(img, id)", "Static method that applies a named filter "
             "(blur, sharpen, edge, emboss, smooth, grayscale, invert, sepia) to a PIL Image"],
            ["_on_crop_finished(rect)", "Maps the rubber-band rectangle from label coordinates "
             "to image coordinates and performs the crop"],
            ["_pil_to_pixmap(img)", "Converts a PIL Image to a QPixmap, handling RGBA and RGB modes"],
            ["_pixmap_to_pil(pixmap)", "Converts a QPixmap back to a PIL Image"],
        ]
        t = Table(method_table, colWidths=[4.5 * cm, 11 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BACKGROUND", (0, 1), (-1, -1), COLOR_WHITE),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)
        self.story.append(Paragraph("Table 4: Key methods of the MainWindow class.", self.styles["Caption"]))

        # 5.3 Image Pipeline
        self._add_subsection("5.3 Image Processing Pipeline")
        self._add_body(
            "The image processing pipeline follows this flow:"
        )
        pipeline_steps = [
            ("<b>1. Load:</b>",
             "PIL.Image.open() reads the file from disk. The image is converted to RGBA mode "
             "for consistent channel handling. The original is stored in <b>_original_image</b> "
             "and a working copy in <b>_base_image</b>."),
            ("<b>2. Adjustments:</b>",
             "When sliders change, <b>_get_adjusted_image()</b> creates a copy of _base_image "
             "and applies <b>ImageEnhance.Brightness</b>, <b>ImageEnhance.Contrast</b>, and "
             "<b>ImageEnhance.Color</b> (saturation) in sequence."),
            ("<b>3. Filters:</b>",
             "When a filter button is clicked, the filter is applied directly to <b>_base_image</b> "
             "using PIL's <b>ImageFilter</b> module or custom pixel manipulation (sepia)."),
            ("<b>4. Transform:</b>",
             "Resize uses <b>Image.resize()</b> with LANCZOS resampling. Crop uses "
             "<b>Image.crop()</b>. Rotate uses <b>Image.rotate()</b> with bicubic resampling."),
            ("<b>5. Display:</b>",
             "The processed PIL image is converted to QPixmap via <b>_pil_to_pixmap()</b>, "
             "scaled to fit the label while preserving aspect ratio, and displayed."),
            ("<b>6. Save:</b>",
             "The adjusted image is saved with <b>Image.save()</b> in the selected format. "
             "JPEG and TIFF accept a quality parameter; PNG preserves transparency."),
        ]
        for title, desc in pipeline_steps:
            self._add_body(f"{title} {desc}")

        # 5.4 PIL/Qt Conversion
        self._add_subsection("5.4 PIL / Qt Interoperability")
        self._add_body(
            "Converting between PIL Image and Qt QPixmap is a critical operation that must "
            "preserve pixel data without corrupting color channels."
        )

        self._add_subsubsection("PIL to QPixmap (_pil_to_pixmap)")
        self._add_body(
            "The conversion extracts raw bytes from the PIL image using <b>tobytes()</b> with "
            "the appropriate mode string ('RGBA' or 'RGB'). A <b>QImage</b> is constructed "
            "from these bytes with the correct format constant (<b>QImage.Format_RGBA8888</b> "
            "or <b>QImage.Format_RGB888</b>), which is then wrapped in a <b>QPixmap</b>."
        )
        self._add_code_block(
            "@staticmethod\n"
            "def _pil_to_pixmap(pil_img: Image.Image) -> QPixmap:\n"
            '    if pil_img.mode == "RGBA":\n'
            '        data = pil_img.tobytes("raw", "RGBA")\n'
            "        qimage = QImage(data, pil_img.width, pil_img.height,\n"
            "                        pil_img.width * 4, QImage.Format_RGBA8888)\n"
            "    else:\n"
            '        rgb_img = pil_img.convert("RGB")\n'
            '        data = rgb_img.tobytes("raw", "RGB")\n'
            "        qimage = QImage(data, rgb_img.width, rgb_img.height,\n"
            "                        rgb_img.width * 3, QImage.Format_RGB888)\n"
            "    return QPixmap.fromImage(qimage)"
        )

        self._add_subsubsection("QPixmap to PIL (_pixmap_to_pil)")
        self._add_body(
            "The reverse conversion reads the QImage bits and reconstructs a PIL Image using "
            "<b>Image.frombytes()</b>. The format is inferred from the QImage format."
        )
        self._add_code_block(
            "@staticmethod\n"
            "def _pixmap_to_pil(pixmap: QPixmap) -> Image.Image:\n"
            "    qimage = pixmap.toImage()\n"
            "    w, h = qimage.width(), qimage.height()\n"
            "    fmt = qimage.format()\n"
            "    if fmt in (QImage.Format_RGBA8888, QImage.Format_ARGB32):\n"
            '        return Image.frombytes("RGBA", (w, h), qimage.bits(), "raw", "RGBA", 0, 1)\n'
            "    else:\n"
            '        return Image.frombytes("RGB", (w, h), qimage.bits(), "raw", "RGB", 0, 1)'
        )

        self.story.append(PageBreak())

    def build_version_history(self):
        """Build the version history / changelog section."""
        self._add_section_title("6. Version History")
        self._add_body("The following table summarizes the release history of ImageSuite Lite.")

        version_table = [
            ["<b>Version</b>", "<b>Date</b>", "<b>Changes</b>"],
            ["1.0.0", "July 2026",
             "Initial release with image loading, brightness/contrast/saturation adjustments, "
             "8 filters, resize, crop, rotate, and multi-format save support."],
        ]
        t = Table(version_table, colWidths=[2 * cm, 2.5 * cm, 11 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("TEXTCOLOR", (0, 0), (-1, 0), COLOR_WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BOX", (0, 0), (-1, -1), 0.5, COLOR_PRIMARY),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 1), (-1, -1), COLOR_WHITE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("SPAN", (0, 1), (0, 1)),
        ]))
        self.story.append(t)
        self._add_spacer(0.3)
        self.story.append(Paragraph("Table 5: Version history.", self.styles["Caption"]))

    # ------------------------------------------------------------------
    # Document Assembly
    # ------------------------------------------------------------------

    def generate(self):
        """Build and save the complete PDF document."""
        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            leftMargin=2.5 * cm,
            rightMargin=2.5 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2.5 * cm,
            title="ImageSuite Lite v1.0.0 - Documentation",
            author="ImageSuite Team",
            subject="ImageSuite Lite User Guide and Technical Documentation",
        )

        # Build content
        self.build_cover_page()
        self.build_table_of_contents()
        self.build_introduction()
        self.build_system_requirements()
        self.build_installation()
        self.build_user_guide()
        self.build_technical_documentation()
        self.build_version_history()

        # Build with numbered canvas
        doc.build(self.story, canvasmaker=NumberedCanvas)
        print(f"[OK] PDF generated: {os.path.abspath(self.output_path)}")


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def main():
    """Generate the documentation PDF."""
    generator = PDFGenerator("documentacion_app.pdf")
    generator.generate()


if __name__ == "__main__":
    main()
