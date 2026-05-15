from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'it-repair-manager-v2-secret-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///repairs_v2.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ═══════════════════════════════════════════════════════════════════
#  HOW THE TRANSLATION SYSTEM WORKS  (interview-ready explanation)
#
#  Pattern: "Dictionary-based i18n with Flask session + context_processor"
#
#  1. STORAGE  — TRANSLATIONS is a nested dict:
#               TRANSLATIONS[lang_code][string_key] = "translated text"
#               All three languages live in one Python file — no .po/.mo
#               files needed, easy to read, easy to extend.
#
#  2. SELECTION — `set_language()` is a @before_request hook.
#               Flask calls it before EVERY request. If the URL contains
#               ?lang=de (or en / ky), it writes that value into the
#               Flask session (a signed, tamper-proof cookie).
#               On subsequent requests the value is read from the cookie,
#               so the choice persists without passing ?lang= every time.
#
#  3. INJECTION — `inject_translations()` is a @context_processor.
#               Flask calls context processors before rendering any
#               template and merges their return dict into the template
#               context. Templates receive `t`, `current_lang`, and
#               `supported_langs` automatically — no explicit passing.
#
#  4. USAGE in templates — {{ t.dashboard }}, {{ t.btn_save }}, etc.
#               Jinja2 dot-notation on a plain Python dict.
#               Status labels like "Pending" come from t.status_pending.
#
#  Trade-offs vs Flask-Babel:
#    + Zero extra dependencies, trivially debuggable, no .pot workflow.
#    - Doesn't handle plural forms, date/number formatting, or RTL.
#      Flask-Babel is better for production apps with 5+ languages.
# ═══════════════════════════════════════════════════════════════════

TRANSLATIONS = {
    # ── GERMAN (default) ──────────────────────────────────────────
    "de": {
        "app_name":            "IT-Repair Manager",
        "app_subtitle":        "Reparaturwerkstatt",
        "nav_dashboard":       "Dashboard",
        "nav_new_repair":      "Neue Reparatur",
        "nav_pending":         "Ausstehend",
        "nav_in_progress":     "In Bearbeitung",
        "nav_completed":       "Abgeschlossen",
        "language":            "Sprache",
        "dashboard":           "Dashboard",
        "orders_shown":        "Aufträge angezeigt",
        "stat_total":          "Gesamtaufträge",
        "stat_pending":        "Ausstehend",
        "stat_in_progress":    "In Bearbeitung",
        "stat_completed":      "Abgeschlossen",
        "repair_orders":       "Reparaturaufträge",
        "search_placeholder":  "Kunde oder Gerät suchen…",
        "filter_all":          "Alle",
        "filter_pending":      "Ausstehend",
        "filter_progress":     "In Bearbeitung",
        "filter_completed":    "Abgeschlossen",
        "th_id":               "Nr.",
        "th_customer":         "Kunde",
        "th_device_type":      "Gerätetyp",
        "th_device":           "Gerät",
        "th_issue":            "Problem",
        "th_status":           "Status",
        "th_technician":       "Techniker",
        "th_price":            "Preis",
        "th_date":             "Datum",
        "th_actions":          "Aktionen",
        "status_pending":      "Ausstehend",
        "status_in_progress":  "In Bearbeitung",
        "status_completed":    "Abgeschlossen",
        "device_smartphone":   "Smartphone",
        "device_laptop":       "Laptop",
        "device_tablet":       "Tablet",
        "device_other":        "Sonstiges",
        "form_new_repair":     "Neue Reparatur",
        "form_edit_repair":    "Reparatur bearbeiten",
        "sec_customer":        "Kundeninformationen",
        "sec_device":          "Geräteinformationen",
        "sec_job":             "Auftragsdetails",
        "lbl_customer_name":   "Kundenname",
        "lbl_phone":           "Telefonnummer",
        "lbl_device_type":     "Gerätetyp",
        "lbl_device_model":    "Gerätemodell",
        "lbl_issue":           "Problembeschreibung",
        "lbl_status":          "Status",
        "lbl_technician":      "Techniker",
        "lbl_price":           "Preis (€)",
        "ph_customer_name":    "z.B. Max Mustermann",
        "ph_phone":            "z.B. +49 151 1234567",
        "ph_device_model":     "z.B. iPhone 14 Pro, Samsung S23…",
        "ph_issue":            "Problem genau beschreiben…",
        "ph_technician":       "z.B. Alex Schmidt",
        "ph_price":            "0.00",
        "hint_device_model":   "Marke, Modell und Variante angeben.",
        "hint_issue":          "So genau wie möglich beschreiben.",
        "hint_optional":       "Optional",
        "btn_save":            "Änderungen speichern",
        "btn_create":          "Reparaturauftrag erstellen",
        "btn_cancel":          "Abbrechen",
        "btn_new_repair":      "Neue Reparatur",
        "required_note":       "Pflichtfelder",
        "view_order_detail":   "Auftragsdetail",
        "view_device_issue":   "Gerät & Problem",
        "view_order_info":     "Auftragsinformationen",
        "view_update_status":  "Status aktualisieren",
        "view_est_cost":       "Preis",
        "view_date_added":     "Hinzugefügt",
        "view_last_updated":   "Zuletzt aktualisiert",
        "view_assigned_tech":  "Techniker",
        "btn_edit":            "Bearbeiten",
        "btn_delete":          "Löschen",
        "btn_update_status":   "Status aktualisieren",
        "btn_back":            "Zurück zum Dashboard",
        "modal_title":         "Löschen bestätigen",
        "modal_body":          "Soll der Reparaturauftrag für",
        "modal_body2":         "wirklich gelöscht werden?",
        "modal_warn":          "Diese Aktion kann nicht rückgängig gemacht werden.",
        "flash_added":         "Reparaturauftrag für {name} erfolgreich hinzugefügt!",
        "flash_updated":       "Reparaturauftrag für {name} erfolgreich aktualisiert!",
        "flash_status":        'Status für {name} auf "{status}" geändert.',
        "flash_deleted":       "Reparaturauftrag für {name} wurde gelöscht.",
        "flash_bad_status":    "Ungültiger Status.",
        "flash_bad_price":     "Preis muss eine gültige Zahl sein.",
        "err_name":            "Kundenname ist erforderlich.",
        "err_phone":           "Telefonnummer ist erforderlich.",
        "err_model":           "Gerätemodell ist erforderlich.",
        "err_issue":           "Problembeschreibung ist erforderlich.",
        "empty_title":         "Keine Reparaturaufträge gefunden",
        "empty_body":          "Starten Sie mit dem ersten Reparaturauftrag.",
        "empty_filtered":      "Suche oder Filter anpassen.",
        "btn_add_first":       "Ersten Auftrag hinzufügen",
        "showing":             "Zeige",
        "records":             "Einträge",
        "last_upd":            "Zuletzt aktualisiert",
    },

    # ── ENGLISH ───────────────────────────────────────────────────
    "en": {
        "app_name":            "IT-Repair Manager",
        "app_subtitle":        "Repair Shop System",
        "nav_dashboard":       "Dashboard",
        "nav_new_repair":      "New Repair",
        "nav_pending":         "Pending",
        "nav_in_progress":     "In Progress",
        "nav_completed":       "Completed",
        "language":            "Language",
        "dashboard":           "Dashboard",
        "orders_shown":        "orders shown",
        "stat_total":          "Total Orders",
        "stat_pending":        "Pending",
        "stat_in_progress":    "In Progress",
        "stat_completed":      "Completed",
        "repair_orders":       "Repair Orders",
        "search_placeholder":  "Search customer or device…",
        "filter_all":          "All",
        "filter_pending":      "Pending",
        "filter_progress":     "In Progress",
        "filter_completed":    "Completed",
        "th_id":               "#",
        "th_customer":         "Customer",
        "th_device_type":      "Device Type",
        "th_device":           "Device",
        "th_issue":            "Issue",
        "th_status":           "Status",
        "th_technician":       "Technician",
        "th_price":            "Price",
        "th_date":             "Date",
        "th_actions":          "Actions",
        "status_pending":      "Pending",
        "status_in_progress":  "In Progress",
        "status_completed":    "Completed",
        "device_smartphone":   "Smartphone",
        "device_laptop":       "Laptop",
        "device_tablet":       "Tablet",
        "device_other":        "Other",
        "form_new_repair":     "New Repair",
        "form_edit_repair":    "Edit Repair",
        "sec_customer":        "Customer Information",
        "sec_device":          "Device Information",
        "sec_job":             "Job Details",
        "lbl_customer_name":   "Customer Name",
        "lbl_phone":           "Phone Number",
        "lbl_device_type":     "Device Type",
        "lbl_device_model":    "Device Model",
        "lbl_issue":           "Issue Description",
        "lbl_status":          "Status",
        "lbl_technician":      "Technician",
        "lbl_price":           "Price (€)",
        "ph_customer_name":    "e.g. John Smith",
        "ph_phone":            "e.g. +1 555 123 4567",
        "ph_device_model":     "e.g. iPhone 14 Pro, Samsung S23…",
        "ph_issue":            "Describe the problem clearly…",
        "ph_technician":       "e.g. Alex Johnson",
        "ph_price":            "0.00",
        "hint_device_model":   "Include brand, model name and variant.",
        "hint_issue":          "Be as specific as possible.",
        "hint_optional":       "Optional",
        "btn_save":            "Save Changes",
        "btn_create":          "Create Repair Order",
        "btn_cancel":          "Cancel",
        "btn_new_repair":      "New Repair",
        "required_note":       "Required fields",
        "view_order_detail":   "Order Detail",
        "view_device_issue":   "Device & Issue",
        "view_order_info":     "Order Information",
        "view_update_status":  "Update Status",
        "view_est_cost":       "Price",
        "view_date_added":     "Date Added",
        "view_last_updated":   "Last Updated",
        "view_assigned_tech":  "Technician",
        "btn_edit":            "Edit",
        "btn_delete":          "Delete",
        "btn_update_status":   "Update Status",
        "btn_back":            "Back to Dashboard",
        "modal_title":         "Confirm Deletion",
        "modal_body":          "Are you sure you want to delete the order for",
        "modal_body2":         "?",
        "modal_warn":          "This action cannot be undone.",
        "flash_added":         "Repair order for {name} added successfully!",
        "flash_updated":       "Repair order for {name} updated successfully!",
        "flash_status":        'Status updated to "{status}" for {name}.',
        "flash_deleted":       "Repair order for {name} has been deleted.",
        "flash_bad_status":    "Invalid status provided.",
        "flash_bad_price":     "Price must be a valid number.",
        "err_name":            "Customer name is required.",
        "err_phone":           "Phone number is required.",
        "err_model":           "Device model is required.",
        "err_issue":           "Issue description is required.",
        "empty_title":         "No repair orders found",
        "empty_body":          "Get started by adding your first repair job.",
        "empty_filtered":      "Try adjusting your search or filter.",
        "btn_add_first":       "Add First Repair",
        "showing":             "Showing",
        "records":             "records",
        "last_upd":            "Last updated",
    },

    # ── KYRGYZ ────────────────────────────────────────────────────
    "ky": {
        "app_name":            "IT-Ремонт Менеджер",
        "app_subtitle":        "Ремонт дүкөнү",
        "nav_dashboard":       "Башкы бет",
        "nav_new_repair":      "Жаңы буйрутма",
        "nav_pending":         "Күтүүдө",
        "nav_in_progress":     "Иштелүүдө",
        "nav_completed":       "Аяктады",
        "language":            "Тил",
        "dashboard":           "Башкы бет",
        "orders_shown":        "буйрутма",
        "stat_total":          "Бардык буйрутмалар",
        "stat_pending":        "Күтүүдө",
        "stat_in_progress":    "Иштелүүдө",
        "stat_completed":      "Аяктады",
        "repair_orders":       "Ремонт буйрутмалары",
        "search_placeholder":  "Кардар же түзмөк издөө…",
        "filter_all":          "Баары",
        "filter_pending":      "Күтүүдө",
        "filter_progress":     "Иштелүүдө",
        "filter_completed":    "Аяктады",
        "th_id":               "№",
        "th_customer":         "Кардар",
        "th_device_type":      "Түзмөк түрү",
        "th_device":           "Түзмөк",
        "th_issue":            "Маселе",
        "th_status":           "Абал",
        "th_technician":       "Техник",
        "th_price":            "Баасы",
        "th_date":             "Дата",
        "th_actions":          "Аракеттер",
        "status_pending":      "Күтүүдө",
        "status_in_progress":  "Иштелүүдө",
        "status_completed":    "Аяктады",
        "device_smartphone":   "Смартфон",
        "device_laptop":       "Ноутбук",
        "device_tablet":       "Планшет",
        "device_other":        "Башка",
        "form_new_repair":     "Жаңы ремонт",
        "form_edit_repair":    "Ремонтту өзгөртүү",
        "sec_customer":        "Кардар маалыматы",
        "sec_device":          "Түзмөк маалыматы",
        "sec_job":             "Иш деталдары",
        "lbl_customer_name":   "Кардардын аты",
        "lbl_phone":           "Телефон номери",
        "lbl_device_type":     "Түзмөк түрү",
        "lbl_device_model":    "Түзмөк модели",
        "lbl_issue":           "Маселенин сүрөттөмөсү",
        "lbl_status":          "Абал",
        "lbl_technician":      "Техник",
        "lbl_price":           "Баасы (€)",
        "ph_customer_name":    "мис. Азамат Бектенов",
        "ph_phone":            "мис. +996 700 123456",
        "ph_device_model":     "мис. iPhone 14 Pro, Samsung S23…",
        "ph_issue":            "Маселени так сүрөттөңүз…",
        "ph_technician":       "мис. Алибек уулу",
        "ph_price":            "0.00",
        "hint_device_model":   "Бренд, модель жана вариантты жазыңыз.",
        "hint_issue":          "Мүмкүн болушунча так болуңуз.",
        "hint_optional":       "Милдеттүү эмес",
        "btn_save":            "Сактоо",
        "btn_create":          "Буйрутма түзүү",
        "btn_cancel":          "Жокко чыгаруу",
        "btn_new_repair":      "Жаңы ремонт",
        "required_note":       "Милдеттүү талаалар",
        "view_order_detail":   "Буйрутма деталдары",
        "view_device_issue":   "Түзмөк & Маселе",
        "view_order_info":     "Буйрутма маалыматы",
        "view_update_status":  "Абалды жаңыртуу",
        "view_est_cost":       "Баасы",
        "view_date_added":     "Кошулган дата",
        "view_last_updated":   "Акыркы жаңыртуу",
        "view_assigned_tech":  "Техник",
        "btn_edit":            "Өзгөртүү",
        "btn_delete":          "Жок кылуу",
        "btn_update_status":   "Абалды жаңыртуу",
        "btn_back":            "Башкы бетке кайтуу",
        "modal_title":         "Жок кылууну ырастоо",
        "modal_body":          "Бул кардардын буйрутмасын жок кылгыңыз келеби:",
        "modal_body2":         "?",
        "modal_warn":          "Бул аракетти кайтарып алуу мүмкүн эмес.",
        "flash_added":         "{name} үчүн буйрутма ийгиликтүү кошулду!",
        "flash_updated":       "{name} үчүн буйрутма жаңыртылды!",
        "flash_status":        '{name} үчүн абал "{status}" деп өзгөртүлдү.',
        "flash_deleted":       "{name} үчүн буйрутма жок кылынды.",
        "flash_bad_status":    "Жараксыз абал.",
        "flash_bad_price":     "Баасы сан болушу керек.",
        "err_name":            "Кардардын аты талап кылынат.",
        "err_phone":           "Телефон номери талап кылынат.",
        "err_model":           "Түзмөк модели талап кылынат.",
        "err_issue":           "Маселенин сүрөттөмөсү талап кылынат.",
        "empty_title":         "Буйрутмалар табылган жок",
        "empty_body":          "Биринчи ремонт буйрутмаңызды кошуңуз.",
        "empty_filtered":      "Издөө же чыпканы өзгөртүп көрүңүз.",
        "btn_add_first":       "Биринчи буйрутманы кошуу",
        "showing":             "Көрсөтүлүүдө",
        "records":             "жазуу",
        "last_upd":            "Акыркы жаңыртуу",
    },
}

SUPPORTED_LANGS = {"de": "Deutsch 🇩🇪", "en": "English 🇬🇧", "ky": "Кыргызча 🇰🇬"}
DEFAULT_LANG    = "de"


def get_lang():
    return session.get("lang", DEFAULT_LANG)


@app.before_request
def set_language():
    """Store ?lang=xx in the session cookie so the choice persists."""
    lang = request.args.get("lang")
    if lang and lang in SUPPORTED_LANGS:
        session["lang"] = lang


@app.context_processor
def inject_translations():
    """
    Inject `t` (the translation dict), `current_lang`, and `supported_langs`
    into every Jinja2 template automatically — no extra template variables needed.
    """
    lang = get_lang()
    return dict(
        t=TRANSLATIONS[lang],
        current_lang=lang,
        supported_langs=SUPPORTED_LANGS,
    )


# ─── Model ───────────────────────────────────────────────────────
class RepairOrder(db.Model):
    id                = db.Column(db.Integer, primary_key=True)
    customer_name     = db.Column(db.String(100), nullable=False)
    phone_number      = db.Column(db.String(20),  nullable=False)
    device_type       = db.Column(db.String(30),  nullable=False, default="Smartphone")
    device_model      = db.Column(db.String(100), nullable=False)
    issue_description = db.Column(db.Text,        nullable=False)
    status            = db.Column(db.String(20),  nullable=False, default="Pending")
    technician        = db.Column(db.String(100), nullable=True)
    price             = db.Column(db.Float,       nullable=True)
    date_added        = db.Column(db.DateTime, default=datetime.utcnow)
    date_updated      = db.Column(db.DateTime, default=datetime.utcnow,
                                               onupdate=datetime.utcnow)


with app.app_context():
    db.create_all()


# ─── Routes ──────────────────────────────────────────────────────
@app.route("/")
def index():
    status_filter = request.args.get("status", "All")
    search_query  = request.args.get("search", "").strip()
    query = RepairOrder.query

    if status_filter != "All":
        query = query.filter_by(status=status_filter)

    if search_query:
        like  = f"%{search_query}%"
        query = query.filter(db.or_(
            RepairOrder.customer_name.ilike(like),
            RepairOrder.device_model.ilike(like),
            RepairOrder.device_type.ilike(like),
            RepairOrder.phone_number.ilike(like),
        ))

    repairs = query.order_by(RepairOrder.date_added.desc()).all()
    stats   = {
        "total":       RepairOrder.query.count(),
        "pending":     RepairOrder.query.filter_by(status="Pending").count(),
        "in_progress": RepairOrder.query.filter_by(status="In Progress").count(),
        "completed":   RepairOrder.query.filter_by(status="Completed").count(),
    }
    return render_template("index.html", repairs=repairs, stats=stats,
                           status_filter=status_filter, search_query=search_query)


@app.route("/add", methods=["GET", "POST"])
def add_repair():
    tr = TRANSLATIONS[get_lang()]
    if request.method == "POST":
        name   = request.form.get("customer_name", "").strip()
        phone  = request.form.get("phone_number",  "").strip()
        dtype  = request.form.get("device_type",   "Smartphone")
        model  = request.form.get("device_model",  "").strip()
        issue  = request.form.get("issue_description", "").strip()
        tech   = request.form.get("technician",    "").strip()
        price_s= request.form.get("price",         "").strip()

        errors = []
        if not name:  errors.append(tr["err_name"])
        if not phone: errors.append(tr["err_phone"])
        if not model: errors.append(tr["err_model"])
        if not issue: errors.append(tr["err_issue"])
        if errors:
            for e in errors: flash(e, "danger")
            return render_template("add_repair.html", form_data=request.form)

        price = None
        if price_s:
            try:   price = float(price_s)
            except ValueError:
                flash(tr["flash_bad_price"], "danger")
                return render_template("add_repair.html", form_data=request.form)

        db.session.add(RepairOrder(
            customer_name=name, phone_number=phone, device_type=dtype,
            device_model=model, issue_description=issue,
            technician=tech or None, price=price))
        db.session.commit()
        flash(tr["flash_added"].format(name=name), "success")
        return redirect(url_for("index"))

    return render_template("add_repair.html", form_data={})


@app.route("/update_status/<int:rid>", methods=["POST"])
def update_status(rid):
    repair = RepairOrder.query.get_or_404(rid)
    tr     = TRANSLATIONS[get_lang()]
    ns     = request.form.get("status")
    if ns not in ["Pending", "In Progress", "Completed"]:
        flash(tr["flash_bad_status"], "danger")
        return redirect(url_for("index"))
    repair.status = ns
    repair.date_updated = datetime.utcnow()
    db.session.commit()
    flash(tr["flash_status"].format(name=repair.customer_name, status=ns), "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:rid>", methods=["GET", "POST"])
def edit_repair(rid):
    repair = RepairOrder.query.get_or_404(rid)
    tr     = TRANSLATIONS[get_lang()]
    if request.method == "POST":
        repair.customer_name     = request.form.get("customer_name", "").strip()
        repair.phone_number      = request.form.get("phone_number",  "").strip()
        repair.device_type       = request.form.get("device_type",   repair.device_type)
        repair.device_model      = request.form.get("device_model",  "").strip()
        repair.issue_description = request.form.get("issue_description", "").strip()
        repair.status            = request.form.get("status", repair.status)
        repair.technician        = request.form.get("technician", "").strip() or None
        price_s                  = request.form.get("price", "").strip()
        price = None
        if price_s:
            try:   price = float(price_s)
            except ValueError:
                flash(tr["flash_bad_price"], "danger")
                return render_template("add_repair.html", form_data=request.form,
                                       repair=repair, edit_mode=True)
        repair.price        = price
        repair.date_updated = datetime.utcnow()
        db.session.commit()
        flash(tr["flash_updated"].format(name=repair.customer_name), "success")
        return redirect(url_for("index"))
    return render_template("add_repair.html", form_data={}, repair=repair, edit_mode=True)


@app.route("/delete/<int:rid>", methods=["POST"])
def delete_repair(rid):
    repair = RepairOrder.query.get_or_404(rid)
    name   = repair.customer_name
    tr     = TRANSLATIONS[get_lang()]
    db.session.delete(repair)
    db.session.commit()
    flash(tr["flash_deleted"].format(name=name), "warning")
    return redirect(url_for("index"))


@app.route("/view/<int:rid>")
def view_repair(rid):
    return render_template("view_repair.html", repair=RepairOrder.query.get_or_404(rid))


if __name__ == "__main__":
    app.run(debug=True)
