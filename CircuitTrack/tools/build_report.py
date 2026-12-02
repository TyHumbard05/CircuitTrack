from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "report-assets"
SCREENSHOTS = ASSETS / "screenshots"
DIAGRAMS = ASSETS / "diagrams"
OUTPUT = ROOT / "output" / "pdf"
DELIVERABLES = ROOT / "deliverables"
OUTPUT.mkdir(parents=True, exist_ok=True)
DELIVERABLES.mkdir(parents=True, exist_ok=True)
DIAGRAMS.mkdir(parents=True, exist_ok=True)

BLUE = colors.HexColor("#1f5fc4")
NAVY = colors.HexColor("#0d2348")
LIGHT_BLUE = colors.HexColor("#eaf2ff")
PALE = colors.HexColor("#f4f7fc")
MID = colors.HexColor("#6b7890")
GREEN = colors.HexColor("#20865a")
RED = colors.HexColor("#b54040")


class CircuitTrackDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(
            filename,
            pagesize=letter,
            rightMargin=0.58 * inch,
            leftMargin=0.58 * inch,
            topMargin=0.68 * inch,
            bottomMargin=0.62 * inch,
            title="CircuitTrack Phase III Final Project Report",
            author="Ty Humbard",
            subject="CS2300 Database Project Phase III",
        )
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="all", frames=[frame], onPage=draw_page))


def draw_page(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#d8e1ef"))
        canvas.line(doc.leftMargin, 0.48 * inch, letter[0] - doc.rightMargin, 0.48 * inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MID)
        canvas.drawString(doc.leftMargin, 0.28 * inch, "CircuitTrack - Phase III Final Report")
        canvas.drawRightString(letter[0] - doc.rightMargin, 0.28 * inch, f"Page {doc.page}")
    canvas.restoreState()


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleBig", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=30,
    leading=35, textColor=NAVY, alignment=TA_CENTER, spaceAfter=16,
))
styles.add(ParagraphStyle(
    name="Subtitle", parent=styles["Normal"], fontName="Helvetica", fontSize=13,
    leading=19, textColor=MID, alignment=TA_CENTER, spaceAfter=12,
))
styles.add(ParagraphStyle(
    name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=20,
    leading=24, textColor=NAVY, spaceBefore=4, spaceAfter=12,
))
styles.add(ParagraphStyle(
    name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=13.5,
    leading=17, textColor=BLUE, spaceBefore=10, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="BodyX", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.3,
    leading=13.2, textColor=colors.HexColor("#24344f"), spaceAfter=7,
))
styles.add(ParagraphStyle(
    name="Small", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.6,
    leading=10, textColor=colors.HexColor("#33425c"),
))
styles.add(ParagraphStyle(
    name="Caption", parent=styles["BodyText"], fontName="Helvetica-Oblique", fontSize=8,
    leading=10, textColor=MID, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=9.2,
    leading=13, textColor=NAVY, leftIndent=8, rightIndent=8, spaceBefore=5, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="Step", parent=styles["BodyText"], fontName="Helvetica", fontSize=9,
    leading=12.5, textColor=colors.HexColor("#24344f"), leftIndent=12, firstLineIndent=-12,
    spaceAfter=5,
))


def p(text, style="BodyX"):
    return Paragraph(text, styles[style])


def bullets(items):
    return [p(f"- {item}", "Step") for item in items]


def section(title):
    return [Paragraph(title, styles["Section"]), Table([[""]], colWidths=[7.35 * inch], rowHeights=[0.035 * inch],
        style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), BLUE), ("BOTTOMPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0)])), Spacer(1, 0.12 * inch)]


def subsection(title):
    return Paragraph(title, styles["Subsection"])


def info_box(title, text, color=LIGHT_BLUE):
    table = Table([[p(title, "Callout")], [p(text)]], colWidths=[7.15 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#c7d6ed")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return table


def make_diagrams():
    phase2 = ROOT / "tmp" / "phase2-render"
    er_source = phase2 / "page-03.png"
    relational_source = phase2 / "page-04.png"
    er_out = DIAGRAMS / "approved-er-eer.png"
    relational_out = DIAGRAMS / "approved-relational-schema.png"
    if er_source.exists():
        with PILImage.open(er_source) as image:
            crop = image.crop((115, 40, 990, 900)).convert("RGBA")
            clean = PILImage.new("RGB", crop.size, "white")
            clean.paste(crop, mask=crop.getchannel("A"))
            clean.save(er_out)
    if relational_source.exists():
        with PILImage.open(relational_source) as image:
            crop = image.crop((130, 95, 985, 1325)).convert("RGBA")
            clean = PILImage.new("RGB", crop.size, "white")
            clean.paste(crop, mask=crop.getchannel("A"))
            clean.save(relational_out)
    return er_out, relational_out


def report_image(path, caption, width=7.15 * inch):
    with PILImage.open(path) as image:
        ratio = image.height / image.width
    flow = Image(str(path), width=width, height=width * ratio)
    return [KeepTogether([flow, p(caption, "Caption")])]


def dictionary_table(name, purpose, columns):
    story = [KeepTogether([subsection(name), p(purpose)])]
    data = [[p("Attribute", "Small"), p("Type / key", "Small"), p("Meaning and integrity constraints", "Small")]]
    for attr, key_type, meaning in columns:
        data.append([p(attr, "Small"), p(key_type, "Small"), p(meaning, "Small")])
    table = Table(data, colWidths=[1.42 * inch, 1.48 * inch, 4.18 * inch], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#ccd6e5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.extend([table, Spacer(1, 0.12 * inch)])
    return story


DATA_DICTIONARY = [
    ("CUSTOMER", "Stores the repair shop customer and mailing/contact identity.", [
        ("customer_id", "INTEGER, PK, identity", "Unique generated customer identifier; required."),
        ("first_name", "VARCHAR(50), NOT NULL", "Customer given name; trimmed and required."),
        ("last_name", "VARCHAR(50), NOT NULL", "Customer family name; trimmed and required."),
        ("email", "VARCHAR(100), nullable", "Optional email; application rejects malformed values."),
        ("street", "VARCHAR(100), nullable", "Optional street address."),
        ("city", "VARCHAR(50), nullable", "Optional city."),
        ("state", "VARCHAR(2), nullable", "Optional two-character state code; normalized to uppercase."),
        ("zip_code", "VARCHAR(10), nullable", "Optional postal code."),
    ]),
    ("CUSTOMER_PHONE", "Implements the multivalued customer phone attribute.", [
        ("customer_id", "INTEGER, PK/FK", "References CUSTOMER; cascades on customer deletion."),
        ("phone_number", "VARCHAR(20), PK", "One unique phone value per customer; required."),
    ]),
    ("DEVICE_TYPE", "Controlled vocabulary for device categories.", [
        ("device_type_id", "INTEGER, PK, identity", "Unique generated category identifier."),
        ("type_name", "VARCHAR(50), UQ, NOT NULL", "Unique category name such as Laptop or Phone."),
        ("description", "VARCHAR(255), nullable", "Optional category explanation."),
    ]),
    ("DEVICE", "Registers a customer's electronic device.", [
        ("device_id", "INTEGER, PK, identity", "Unique generated device identifier."),
        ("customer_id", "INTEGER, FK, NOT NULL", "Owner; references CUSTOMER with deletion restricted."),
        ("device_type_id", "INTEGER, FK, NOT NULL", "Classification; references DEVICE_TYPE."),
        ("brand", "VARCHAR(50), NOT NULL", "Manufacturer or brand; required."),
        ("model", "VARCHAR(80), NOT NULL", "Device model; required."),
        ("serial_number", "VARCHAR(100), UQ, nullable", "Optional globally unique serial number."),
    ]),
    ("TECHNICIAN", "Stores technicians who work on repair jobs and diagnostics.", [
        ("technician_id", "INTEGER, PK, identity", "Unique generated technician identifier."),
        ("first_name", "VARCHAR(50), NOT NULL", "Technician given name."),
        ("last_name", "VARCHAR(50), NOT NULL", "Technician family name."),
        ("email", "VARCHAR(100), UQ, NOT NULL", "Unique technician contact email."),
        ("specialty", "VARCHAR(100), nullable", "Optional repair specialty."),
    ]),
    ("REPAIR_JOB", "Tracks intake, status, dates, description, and labor charge for a repair.", [
        ("repair_id", "INTEGER, PK, identity", "Unique generated repair identifier."),
        ("device_id", "INTEGER, FK, NOT NULL", "Device being repaired; deletion restricted."),
        ("date_received", "DATE, NOT NULL", "Intake date; application disallows future dates."),
        ("problem_description", "TEXT, NOT NULL", "Customer-reported problem; required, max 500 in UI/API."),
        ("status", "VARCHAR(30), NOT NULL", "One of Received, Diagnosing, Waiting for Parts, Repairing, Completed."),
        ("completion_date", "DATE, nullable", "Set when completed; cannot precede date_received."),
        ("labor_cost", "NUMERIC(10,2), NOT NULL", "Nonnegative labor amount; defaults to 0."),
    ]),
    ("PART", "Maintains replacement part catalog, current cost, and on-hand inventory.", [
        ("part_id", "INTEGER, PK, identity", "Unique generated part identifier."),
        ("part_name", "VARCHAR(100), NOT NULL", "Required part name."),
        ("description", "VARCHAR(255), nullable", "Optional part description."),
        ("unit_cost", "NUMERIC(10,2), NOT NULL", "Nonnegative current unit cost."),
        ("quantity_in_stock", "INTEGER, NOT NULL", "Nonnegative on-hand quantity; defaults to 0."),
    ]),
    ("SUPPLIER", "Stores supplier contact information.", [
        ("supplier_id", "INTEGER, PK, identity", "Unique generated supplier identifier."),
        ("supplier_name", "VARCHAR(100), NOT NULL", "Required supplier name."),
        ("email", "VARCHAR(100), nullable", "Optional validated supplier email."),
        ("phone_number", "VARCHAR(20), nullable", "Optional supplier phone."),
    ]),
    ("DIAGNOSTIC_STEP", "Weak entity that records ordered diagnostic work for a repair.", [
        ("repair_id", "INTEGER, PK/FK", "Owning repair; cascades on repair deletion."),
        ("step_number", "INTEGER, PK", "Positive sequence number within the repair."),
        ("technician_id", "INTEGER, FK, NOT NULL", "Technician who performed the step; deletion restricted."),
        ("description", "TEXT, NOT NULL", "Required diagnostic action."),
        ("result", "TEXT, nullable", "Optional diagnostic result."),
        ("date_performed", "DATE, NOT NULL", "Cannot precede intake or be in the future."),
    ]),
    ("REPAIR_TECHNICIAN", "Resolves the M:N technician-to-repair relationship.", [
        ("repair_id", "INTEGER, PK/FK", "Repair assignment; cascades on repair deletion."),
        ("technician_id", "INTEGER, PK/FK", "Assigned technician; deletion restricted."),
        ("hours_worked", "NUMERIC(6,2), NOT NULL", "Nonnegative recorded hours; defaults to 0."),
    ]),
    ("REPAIR_PART", "Resolves parts used on repairs and preserves historical pricing.", [
        ("repair_id", "INTEGER, PK/FK", "Repair using the part; cascades on repair deletion."),
        ("part_id", "INTEGER, PK/FK", "Part used; deletion restricted."),
        ("quantity_used", "INTEGER, NOT NULL", "Positive quantity deducted from inventory."),
        ("price_at_time_of_repair", "NUMERIC(10,2), NOT NULL", "Nonnegative price snapshot used in total cost."),
    ]),
    ("SUPPLIER_PART", "Resolves supplier quotes for parts.", [
        ("supplier_id", "INTEGER, PK/FK", "Supplier; cascades on supplier deletion."),
        ("part_id", "INTEGER, PK/FK", "Quoted part; cascades on part deletion."),
        ("supplier_price", "NUMERIC(10,2), NOT NULL", "Nonnegative current quoted price."),
    ]),
]


def build_story():
    er_image, relational_image = make_diagrams()
    story = []

    story.extend([
        Spacer(1, 0.7 * inch),
        p("CS2300 DATABASE PROJECT", "Subtitle"),
        Paragraph("CircuitTrack", styles["TitleBig"]),
        p("Phase III: Database Implementation, Testing, and User Documentation", "Subtitle"),
        Spacer(1, 0.35 * inch),
        Table([["CT"]], colWidths=[0.82 * inch], rowHeights=[0.82 * inch], hAlign="CENTER", style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), BLUE),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
            ("FONT", (0, 0), (-1, -1), "Helvetica-Bold", 22),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#8bb8ff")),
        ])),
        Spacer(1, 0.45 * inch),
        p("Group: CircuitTrack", "Subtitle"),
        p("Group member: Ty Humbard (solo)", "Subtitle"),
        p("COMP SCI 2300 - File Structures and Introduction to Database Systems", "Subtitle"),
        p("Fall 2026", "Subtitle"),
        Spacer(1, 0.35 * inch),
        info_box("Submission contents", "CircuitTrack_source.zip contains the complete application and database setup. CircuitTrack_report.pdf contains the revised design, implementation notes, installation instructions, test evidence, and illustrated user manual."),
        PageBreak(),
    ])

    story.extend(section("1. Revised Problem Statement"))
    story.extend([
        p("CircuitTrack is an electronics repair management system for small repair shops and independent technicians. It replaces disconnected paper records and spreadsheets with a relational database that keeps customers, devices, repair jobs, technicians, diagnostic steps, parts, suppliers, inventory, and pricing connected in one system."),
        p("The application supports day-to-day repair work from intake through completion. Staff can register customers and devices, open repair jobs, update status, assign technicians, record diagnostic results, deduct parts from inventory, maintain suppliers and price quotes, and retrieve customer or device service history. Dashboard and report views summarize work in progress, low stock, completed repair costs, and technician workload."),
        p("A relational database is essential because the information has strong and persistent relationships. One customer can own multiple devices; one device can return for many repairs; one repair can involve multiple technicians, parts, and diagnostic steps; and suppliers may quote multiple parts. Keys, foreign keys, uniqueness rules, checks, and transactions preserve these relationships and prevent invalid or partial updates."),
        info_box("Phase III revision", "The Phase I problem and approved conceptual design remain intact. Phase III completes the working web interface, expands validation and reporting, implements transactional inventory use, synchronizes PostgreSQL and ORM types, and adds repeatable automated verification."),
        subsection("Project scope and users"),
    ])
    story.extend(bullets([
        "Primary users are repair-shop staff who may not have database knowledge.",
        "The browser interface is the only interface required for normal use; no SQL is exposed to end users.",
        "The implementation uses a relational DBMS. PostgreSQL is the required production/setup target; SQLite is available as a zero-configuration local demonstration mode.",
        "All included records are fictional demonstration data.",
    ]))
    story.append(PageBreak())

    story.extend(section("2. Revised Conceptual Database Design"))
    story.extend([
        p("The approved Phase I ER/EER design is retained. It contains eight entity sets: Customer, Device, DeviceType, RepairJob, Technician, Part, Supplier, and the weak entity DiagnosticStep."),
        subsection("Relationships and cardinalities"),
    ])
    story.extend(bullets([
        "Customer OWNS Device - 1:N.",
        "Device CLASSIFIED_AS DeviceType - N:1.",
        "Device HAS_REPAIR RepairJob - 1:N.",
        "Technician ASSIGNED_TO RepairJob - M:N, with HoursWorked.",
        "RepairJob USES Part - M:N, with QuantityUsed and PriceAtTimeOfRepair.",
        "Supplier SUPPLIES Part - M:N, with SupplierPrice.",
        "RepairJob HAS_STEP DiagnosticStep - 1:N identifying relationship.",
        "DiagnosticStep PERFORMED_BY Technician - N:1.",
    ]))
    story.extend(report_image(er_image, "Figure 1. Instructor-approved ER/EER diagram retained from Phase I.", 7.0 * inch))
    story.append(p("The model demonstrates composite attributes, a multivalued customer phone number, total participation, a weak entity, relationship attributes, and the derived RepairJob.TotalCost value. TotalCost is calculated as LaborCost plus the sum of QuantityUsed multiplied by PriceAtTimeOfRepair; it is not redundantly stored."))
    story.append(PageBreak())

    story.extend(section("3. Revised Logical Database Design"))
    story.extend([
        p("The conceptual model maps to twelve relations. Composite customer name and address attributes are decomposed into atomic columns. CUSTOMER_PHONE represents the multivalued phone attribute. The three M:N relationships map to REPAIR_TECHNICIAN, REPAIR_PART, and SUPPLIER_PART. DIAGNOSTIC_STEP uses the composite primary key (repair_id, step_number)."),
    ])
    story.extend(report_image(relational_image, "Figure 2. Approved relational schema. Phase III implementation uses PostgreSQL NUMERIC for all money and hours columns.", 5.15 * inch))
    story.extend([
        subsection("Functional dependency and normalization review"),
        p("Each base relation is in third normal form for the implemented attributes. Every non-key attribute depends on the key, the whole key, and nothing but the key. Repeating phone numbers and all M:N relationship attributes are separated. Supplier price depends on the full (supplier_id, part_id) key. Historical repair price depends on the full (repair_id, part_id) key and intentionally remains independent from a part's changing current unit cost."),
        subsection("Integrity rules"),
    ])
    story.extend(bullets([
        "Primary and foreign keys enforce identity and referential integrity.",
        "Unique constraints protect device serial numbers, device type names, and technician email addresses.",
        "Check constraints keep inventory, money, hours, diagnostic step numbers, and quantities nonnegative or positive as appropriate.",
        "Repair status is restricted to five supported workflow values.",
        "Delete behavior uses CASCADE only for true dependent records and RESTRICT for referenced business records.",
    ]))
    story.append(PageBreak())

    story.extend(section("3.1 Data Dictionary"))
    story.append(p("The following dictionary documents the implemented PostgreSQL schema and matching SQLAlchemy ORM model."))
    for name, purpose, columns in DATA_DICTIONARY:
        story.extend(dictionary_table(name, purpose, columns))
    story.append(PageBreak())

    story.extend(section("4. Application Program Design"))
    story.extend([
        subsection("Architecture"),
        p("CircuitTrack uses a React single-page web interface, a FastAPI application service, SQLAlchemy for relational persistence, and PostgreSQL for the standalone database deliverable. In production, the compiled React application is served by FastAPI from the same origin. In local development, Vite serves the interface and forwards API requests to FastAPI."),
        Table([
            [p("Layer", "Small"), p("Responsibility", "Small"), p("Implementation", "Small")],
            [p("Presentation", "Small"), p("Forms, tables, navigation, status badges, live feedback, responsive layout.", "Small"), p("React and CSS", "Small")],
            [p("Application", "Small"), p("Validation, search, reports, workflow rules, HTTP error handling.", "Small"), p("FastAPI and Pydantic", "Small")],
            [p("Persistence", "Small"), p("Sessions, transactions, joins, aggregates, row locking, ORM/schema consistency.", "Small"), p("SQLAlchemy 2", "Small")],
            [p("Database", "Small"), p("Tables, keys, relationships, checks, data, role and privileges.", "Small"), p("PostgreSQL database.sql", "Small")],
        ], colWidths=[1.15 * inch, 3.8 * inch, 2.1 * inch], style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cad5e5")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
            ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])),
        subsection("Major user functions"),
    ])
    story.extend(bullets([
        "Insert: create customers, devices, repair jobs, parts, suppliers, diagnostic steps, technician assignments, part usage, and supplier quotes.",
        "Modify: update repair status, technician hours, part records, supplier records, and supplier quotes.",
        "Delete: remove unused parts only after dependency checks; referenced repair history is protected.",
        "Input queries: global search; customer history by name, email, or ID; repairs by ID, customer, device, problem, status, and date; parts by name and stock threshold.",
        "Join queries: dashboard repair queue, customer history, device service history, repair details, supplier comparison, and technician workload.",
        "Aggregates: average, minimum, maximum, sum, and count for completed repair totals; counts for active/waiting jobs; total technician hours and low-stock inventory value.",
    ]))
    story.extend([
        subsection("Transactional repair-part workflow"),
        p("When a part is added to a repair, the service begins one database transaction, locks the selected part row on PostgreSQL, confirms the repair and part exist, confirms sufficient inventory, adds or increments REPAIR_PART using the current unit cost as the historical price, decrements PART.quantity_in_stock, and commits both changes together. Any integrity or concurrency failure rolls back the transaction so part usage and stock cannot diverge."),
        subsection("Validation and error handling"),
    ])
    story.extend(bullets([
        "Pydantic models trim text and enforce required lengths, nonnegative numbers, positive quantities, and simple email validity.",
        "Dates cannot be in the future; diagnostic dates cannot precede repair intake.",
        "Customer and device references are checked before creation; serial numbers remain unique.",
        "Database constraint failures are rolled back and translated into clear 4xx responses.",
        "The interface displays busy states, disabled actions, success notices, and readable server validation messages.",
    ]))
    story.append(PageBreak())

    story.extend(section("4.1 Testing and Verification"))
    story.extend([
        p("Automated tests use a temporary SQLite database seeded with the same fictional data and exercise the service through its HTTP interface. A separate schema-consistency test confirms that every ORM table and column appears in the PostgreSQL setup script and that the script contains credentials, seed data, transaction boundaries, and grants."),
        subsection("Automated coverage"),
    ])
    story.extend(bullets([
        "Health, dashboard counts, completed-cost aggregates, and total revenue.",
        "Customer creation, trimming, state/email validation, phone de-duplication, and search.",
        "Device creation, unique serial enforcement, device search, and service history.",
        "Repair creation, date/status validation, search, status filters, and date filters.",
        "Technician assignment, diagnostic sequence/date rules, completion and reopen behavior.",
        "Transactional part use, historical pricing, total-cost calculation, and insufficient-stock protection.",
        "Supplier and part modification, quote upsert and ordering, protected deletion, workload, and low-stock reporting.",
        "PostgreSQL database.sql coverage of all ORM relations and columns.",
    ]))
    story.extend([
        subsection("Browser workflow verification"),
        p("The final interface was exercised in a real Chrome window against the running FastAPI service. The verification created a customer, registered a device, opened a repair, changed repair status, inspected supplier quotes, ran reports, and opened the device service history. The production frontend build also completed successfully."),
        info_box("Verified result", "10 automated tests pass, the React production build succeeds, Python modules compile, and the documented browser workflows complete with live database updates.", colors.HexColor("#eaf8f1")),
        subsection("Environment limitation"),
        p("The PostgreSQL SQL file is complete and is checked against the ORM schema, but this workstation could not execute a live PostgreSQL import because Docker Desktop reported that Windows Subsystem for Linux was not installed and no local PostgreSQL server was available. The exact psql import command is documented below. SQLite-backed API and GUI verification is complete."),
        PageBreak(),
    ])

    story.extend(section("5. Installation Instructions"))
    story.extend([
        subsection("Intended operating system"),
        p("The project is prepared and verified on Windows 11 using PowerShell. The Python, Node.js, PostgreSQL, and browser components are cross-platform; equivalent shell commands can be used on macOS or Linux."),
        subsection("Dependencies"),
    ])
    story.extend(bullets([
        "Python 3.11 or newer with pip.",
        "Node.js 20 or newer with npm.",
        "PostgreSQL 15 or newer for the final relational database instance.",
        "A modern browser such as Chrome, Edge, or Firefox.",
    ]))
    story.extend([
        subsection("Option A: automated Windows setup"),
        p("1. Extract CircuitTrack_source.zip."),
        p("2. Open PowerShell in the extracted CircuitTrack folder."),
        p("3. Run: <font name='Courier'>powershell -ExecutionPolicy Bypass -File .\\install.ps1 -Dev</font>"),
        p("4. The script creates a Python virtual environment, installs backend and test dependencies, initializes demo data, installs frontend packages, and builds the frontend."),
        subsection("Option B: PostgreSQL database setup"),
        p("1. Start PostgreSQL and create an empty database: <font name='Courier'>createdb -U postgres circuittrack</font>"),
        p("2. From the backend folder run: <font name='Courier'>psql -U postgres -d circuittrack -f database.sql</font>"),
        p("3. The script creates all twelve tables, keys, checks, relationships, fictional data, and the login below."),
        Table([
            [p("Setting", "Small"), p("Value", "Small")],
            [p("Database", "Small"), p("circuittrack", "Small")],
            [p("User", "Small"), p("circuittrack_app", "Small")],
            [p("Demonstration password", "Small"), p("CircuitTrack_ChangeMe_2026!", "Small")],
            [p("DATABASE_URL", "Small"), p("postgresql+psycopg://circuittrack_app:CircuitTrack_ChangeMe_2026!@localhost:5432/circuittrack", "Small")],
        ], colWidths=[1.7 * inch, 5.35 * inch], style=TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cad5e5")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])),
        p("Change the demonstration password before any real deployment. The script must be run by a PostgreSQL administrator because it creates a login role and grants privileges."),
        subsection("Run in development"),
        p("Backend PowerShell window: <font name='Courier'>cd backend; .\\.venv\\Scripts\\Activate.ps1; uvicorn app.main:app --reload</font>"),
        p("Frontend PowerShell window: <font name='Courier'>cd frontend; npm run dev</font>"),
        p("Open <font name='Courier'>http://127.0.0.1:5173</font>. The frontend proxies API calls to <font name='Courier'>http://127.0.0.1:8000</font>."),
        subsection("Local SQLite demonstration mode"),
        p("If PostgreSQL is not available, leave DATABASE_URL unset. The backend will create backend/circuittrack.db and seed fictional records automatically. This mode is convenient for grading the interface but the standalone PostgreSQL script remains the required database deliverable."),
        subsection("Run verification"),
        p("Backend: <font name='Courier'>.\\backend\\.venv\\Scripts\\python.exe -m pytest -q backend\\tests</font>"),
        p("Frontend: <font name='Courier'>cd frontend; npm run build</font>"),
        PageBreak(),
    ])

    story.extend(section("6. User Manual"))
    story.extend([
        p("CircuitTrack is designed for repair-shop staff. Start the application and open the browser address shown in the installation section. The green Database online indicator confirms that the interface can reach the service."),
        subsection("6.1 Dashboard and navigation"),
    ])
    story.extend(bullets([
        "Use the tabs to open Dashboard, Customers, Devices, Repairs, Inventory, or Reports.",
        "The Dashboard shows active repairs, jobs waiting for parts, completed repairs, low-stock parts, recent repair jobs, and completed repair value.",
        "Select a row in Recent repair jobs to open the repair workspace.",
        "Use the top search box to quickly locate matching customers, devices, repairs, or parts and then continue in the relevant tab.",
    ]))
    story.extend(report_image(SCREENSHOTS / "01-dashboard.png", "Figure 3. Live repair operations dashboard."))
    story.append(PageBreak())

    story.extend([
        subsection("6.2 Add a customer"),
        p("1. Select Customers, then complete First name and Last name. Email, phone, and address fields are optional."),
        p("2. If a state is supplied, enter its two-letter code."),
        p("3. Select Add customer. A success message appears and the new customer is listed immediately."),
        subsection("6.3 Register a device"),
        p("1. Select Devices and choose the owner and device type."),
        p("2. Enter the brand and model. Enter a serial number if one is available; serial numbers must be unique."),
        p("3. Select Register device. The new record appears in the device registry."),
        subsection("6.4 Open and manage a repair"),
        p("1. Select Repairs, choose the device, enter the problem description, received date, and labor estimate, then select Create repair."),
        p("2. Open a repair row. Use Status to move the job through Received, Diagnosing, Waiting for Parts, Repairing, and Completed."),
        p("3. In Assigned technicians, choose a technician, enter hours, and select Assign / update."),
        p("4. In Diagnostic log, choose the technician, enter the diagnostic action and result, then select Add step."),
        p("5. In Parts used, choose a part and quantity, then select Add part. Inventory is deducted only if enough stock is available. The repair total updates using the preserved historical part price."),
    ])
    story.extend(report_image(SCREENSHOTS / "02-repair-detail.png", "Figure 4. Repair workspace with status, technician, diagnostic, and part controls."))
    story.append(PageBreak())

    story.extend([
        subsection("6.5 Maintain parts and suppliers"),
        p("1. Select Inventory to review cost, on-hand quantity, and low-stock warnings."),
        p("2. Use Add part to create inventory. Use Edit to correct a part. Delete is permitted only when no repair or supplier quote references the part."),
        p("3. Use Add supplier to store sourcing contacts."),
        p("4. Select a part name in the inventory table. Existing supplier quotes appear from lowest price to highest."),
        p("5. Choose a supplier, enter the quoted price, and select Save quote. Repeating this for the same supplier and part updates the existing quote."),
    ])
    story.extend(report_image(SCREENSHOTS / "03-inventory.png", "Figure 5. Inventory management and low-stock status."))
    story.extend(report_image(SCREENSHOTS / "04-supplier-quotes.png", "Figure 6. Supplier quote comparison and quote entry."))
    story.append(PageBreak())

    story.extend([
        subsection("6.6 Search and reports"),
        p("1. Select Reports to view completed-repair counts and average, minimum, and maximum total cost."),
        p("2. Under Customer repair history, enter a customer name, email, or ID and select Search. Select View to see all devices and jobs for that customer."),
        p("3. Under Repair search, enter a repair ID, customer, device, or problem phrase and select Search."),
        p("4. Review Technician workload for active assignments and total recorded hours."),
        p("5. Review Low-stock report for parts with five or fewer units and their inventory value."),
    ])
    story.extend(report_image(SCREENSHOTS / "05-reports.png", "Figure 7. Joined search and aggregate reports."))
    story.append(PageBreak())

    story.extend([
        subsection("6.7 View device service history"),
        p("1. Select Devices."),
        p("2. Find the device and select View history."),
        p("3. The timeline shows every repair for that device, including status, intake date, problem, and diagnostic steps."),
        p("4. Select a Repair number to return to the repair workspace."),
    ])
    story.extend(report_image(SCREENSHOTS / "06-device-history.png", "Figure 8. Device repair history timeline."))
    story.extend([
        subsection("6.8 Common messages"),
    ])
    story.extend(bullets([
        "Required fields are marked with an asterisk and actions remain disabled until key selections are made.",
        "A duplicate serial number, invalid date, invalid email, or unsupported status produces a clear validation message.",
        "If a part does not have enough stock, no inventory or repair-part change is saved.",
        "Database online means the backend is reachable. If it changes to an error, verify that the backend server is running.",
    ]))
    story.append(PageBreak())

    story.extend(section("7. Demonstration Walkthrough"))
    story.extend([
        p("The in-class demonstration should remain entirely in the user interface and avoid database or code terminology. The following sequence takes approximately five to seven minutes."),
    ])
    demo = [
        ("1. Orient the audience", "Open Dashboard. Explain that the shop can see active work, waiting jobs, low stock, and completed value at a glance."),
        ("2. Intake", "Open Customers and add a fictional customer. Open Devices and register a device for that customer."),
        ("3. Start work", "Open Repairs and create a repair for the new device with a clear problem description and labor estimate."),
        ("4. Manage the job", "Open the repair. Assign a technician, add a diagnostic action and result, change the status, and add a part. Point out the updated total."),
        ("5. Source inventory", "Open Inventory, select a part, compare supplier quotes, and show the low-stock badge."),
        ("6. Retrieve history", "Open Devices and view the new device's repair history. Use the repair link to reopen the job."),
        ("7. Make decisions", "Open Reports. Search by customer or problem, show technician workload, and explain the completed-cost cards."),
        ("8. Close", "Return to Dashboard and summarize that all shop records stay connected and searchable."),
    ]
    demo_table = Table([[p(a, "Small"), p(b, "Small")] for a, b in demo], colWidths=[1.45 * inch, 5.65 * inch])
    demo_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cad5e5")),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.white, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([demo_table, Spacer(1, 0.15 * inch), info_box("Presentation rule", "Use fictional data, keep the story focused on repair-shop tasks, and show only the web interface. Do not walk through code or diagrams during the live demonstration."),
                  subsection("Final deliverable checklist")])
    story.extend(bullets([
        "CircuitTrack_source.zip - application source, requirements, installation script, tests, and standalone database.sql.",
        "CircuitTrack_report.pdf - revised design, data dictionary, program design, installation, illustrated user manual, verification, and demo walkthrough.",
        "Git branch phase3-completion - verified implementation while main remains unchanged.",
    ]))
    return story


def main():
    report = OUTPUT / "CircuitTrack_report.pdf"
    doc = CircuitTrackDoc(str(report))
    doc.build(build_story())
    (DELIVERABLES / "CircuitTrack_report.pdf").write_bytes(report.read_bytes())
    print(report)


if __name__ == "__main__":
    main()
