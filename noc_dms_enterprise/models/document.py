import base64
import io
from odoo import models, fields, api, _
from odoo.exceptions import UserError

try:
    from odoo.http import request
except Exception:  # pragma: no cover
    request = None


class DMSDocument(models.Model):
    _name = "noc.dms.document"
    _description = "DMS Document"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(string="Title", required=True, tracking=True)
    document_number = fields.Char(string="Document No.", readonly=True, copy=False, index=True)
    folder_id = fields.Many2one("noc.dms.folder", string="Folder", required=True, index=True)
    folder_path = fields.Char(related="folder_id.complete_name", string="Folder Path", store=True, index=True)
    owner_id = fields.Many2one("res.users", string="Owner", default=lambda self: self.env.user, index=True)
    department = fields.Char(related="folder_id.department", store=True, index=True)
    branch = fields.Char(related="folder_id.branch", store=True, index=True)
    year = fields.Integer(string="Year", default=lambda self: fields.Date.today().year, index=True)
    confidentiality_level = fields.Selection([
        ("public", "Public"),
        ("internal", "Internal"),
        ("confidential", "Confidential"),
        ("secret", "Top Secret"),
    ], default="internal", tracking=True, index=True)
    state = fields.Selection([
        ("draft", "Draft"),
        ("review", "In Review"),
        ("approved", "Approved"),
        ("signed", "Signed"),
        ("archived", "Archived"),
    ], default="draft", tracking=True, index=True)
    tags = fields.Char(string="Tags")
    file = fields.Binary(string="File", attachment=True)
    filename = fields.Char(string="Filename")
    expiry_date = fields.Date(string="Expiry Date", index=True)

    signature_ids = fields.One2many("noc.dms.signature", "document_id", string="Signatures")
    signature_count = fields.Integer(compute="_compute_signature_count", string="Signatures")

    required_signer_ids = fields.Many2many(
        "res.users",
        "noc_dms_doc_required_signer_rel",
        "doc_id",
        "user_id",
        string="Required Signers",
        tracking=True,
    )
    signature_mode = fields.Selection([
        ("sequential", "Sequential"),
        ("parallel", "Parallel"),
    ], default="sequential", string="Signature Mode", tracking=True)
    signature_done_ids = fields.Many2many("res.users", compute="_compute_signature_progress", string="Signed By")
    signature_pending_ids = fields.Many2many("res.users", compute="_compute_signature_progress", string="Pending Signers")
    is_signature_complete = fields.Boolean(compute="_compute_signature_progress", string="Signature Complete")
    is_locked_after_signature = fields.Boolean(
        string="Locked After Signature", compute="_compute_is_locked_after_signature"
    )

    original_attachment_id = fields.Many2one("ir.attachment", string="Original File (Base)", readonly=True, copy=False)
    original_filename = fields.Char(string="Original Filename", readonly=True, copy=False)

    @api.depends("signature_ids")
    def _compute_signature_count(self):
        for rec in self:
            rec.signature_count = len(rec.signature_ids)

    @api.depends("signature_ids", "required_signer_ids")
    def _compute_signature_progress(self):
        for doc in self:
            signed_users = doc.signature_ids.filtered(lambda s: s.status == "signed").mapped("user_id")
            req_users = doc.required_signer_ids
            pending = req_users - signed_users
            doc.signature_done_ids = signed_users
            doc.signature_pending_ids = pending
            doc.is_signature_complete = bool(req_users and not pending)

    @api.depends("state", "required_signer_ids", "signature_ids")
    def _compute_is_locked_after_signature(self):
        for doc in self:
            doc.is_locked_after_signature = bool(doc.is_signature_complete or doc.state == "signed")

    @api.model
    def create(self, vals):
        if not vals.get("document_number"):
            vals["document_number"] = self.env["ir.sequence"].next_by_code("dms.document") or "DOC-00000"
        rec = super().create(vals)
        rec._create_audit_log("upload", notes="Document created")
        return rec

    def write(self, vals):
        protected_fields = {"file", "filename", "folder_id", "confidentiality_level", "year"}
        for doc in self:
            if doc.is_signature_complete or doc.state == "signed":
                if protected_fields.intersection(set(vals.keys())):
                    if not self.env.context.get("allow_signed_edit") and not self.env.user.has_group(
                        "noc_dms_enterprise.group_dms_manager"
                    ):
                        doc._create_audit_log(
                            action="lock_violation",
                            notes=f"Attempted fields: {', '.join(sorted(protected_fields.intersection(set(vals.keys()))))}",
                        )
                        raise UserError(
                            _("This signed document is locked. You cannot modify the file or core metadata after signature completion.")
                        )
        return super().write(vals)

    def _create_audit_log(self, action, reason=None, notes=None):
        self.ensure_one()
        ip = None
        try:
            if request and getattr(request, "httprequest", None):
                ip = request.httprequest.remote_addr
        except Exception:
            ip = None
        self.env["noc.dms.audit"].create({
            "document_id": self.id,
            "user_id": self.env.user.id,
            "action": action,
            "reason": reason,
            "notes": notes,
            "ip_address": ip or "system",
        })

    def action_set_review(self):
        self.write({"state": "review"})

    def action_set_approved(self):
        self.write({"state": "approved"})

    def action_set_signed(self):
        self.write({"state": "signed"})

    def action_set_archived(self):
        self.write({"state": "archived"})

    def action_open_sign_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Sign Document"),
            "res_model": "noc.dms.signature.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_document_id": self.id,
                "default_signer_id": self.env.user.id,
            },
        }

    def action_open_upload_original_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Upload ORIGINAL"),
            "res_model": "noc.dms.original.upload.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_document_id": self.id,
                "default_original_filename": (self.original_filename or self.filename or ""),
            },
        }

    def action_open_reset_signatures_wizard(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Reset Signatures"),
            "res_model": "noc.dms.reset.signature.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_document_id": self.id},
        }

    def action_download_document(self):
        self.ensure_one()
        self._create_audit_log(action="download", notes="Document downloaded")
        return {
            "type": "ir.actions.act_url",
            "url": f"/web/content/{self._name}/{self.id}/file/{self.filename}?download=true",
            "target": "self",
        }

    def _backup_original_attachment(self):
        self.ensure_one()
        if not self.file or self.original_attachment_id:
            return
        att_name = f"ORIGINAL - {self.document_number or self.name}"
        att = self.env["ir.attachment"].create({
            "name": att_name,
            "res_model": self._name,
            "res_id": self.id,
            "type": "binary",
            "datas": self.file,
            "mimetype": "application/pdf" if (self.filename or "").lower().endswith(".pdf") else False,
        })
        self.write({
            "original_attachment_id": att.id,
            "original_filename": self.filename or "",
        })

    def _get_base_pdf_bytes(self):
        self.ensure_one()
        if self.original_attachment_id and self.original_attachment_id.datas:
            fname = (self.original_filename or self.original_attachment_id.name or "").lower()
            if fname.endswith(".pdf"):
                return base64.b64decode(self.original_attachment_id.datas)
            return None
        if self.file and (self.filename or "").lower().endswith(".pdf"):
            return base64.b64decode(self.file)
        return None

    def _build_signature_page_pdf(self, doc_no):
        import io
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.utils import ImageReader

        page_w, page_h = A4
        left = 40
        right = page_w - 40
        top = page_h - 50
        bottom = 50
        header_h = 90
        table_header_h = 25
        row_h = 70
        x_signer = left
        x_date = left + 180
        x_note = left + 320
        x_sig = left + 460
        sig_w = 80
        sig_h = 40
        sigs = self.signature_ids.filtered(lambda s: s.status == "signed").sorted(
            key=lambda s: (s.sequence or 0, s.signature_date or s.create_date or fields.Datetime.now())
        )
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(page_w, page_h))

        def draw_page_header(page_no):
            c.setFont("Helvetica-Bold", 16)
            c.drawString(left, top, "Signature Page")
            c.setFont("Helvetica", 1)
            c.drawString(left, top - 2, "NOC_DMS_SIGNATURE_PAGE")
            c.setFont("Helvetica", 10)
            c.drawString(left, top - 22, f"Document No: {doc_no}")
            c.drawString(left, top - 38, f"Title: {self.name or ''}")
            c.drawRightString(right, top - 22, f"Page {page_no}")
            y_th = top - header_h
            c.setFont("Helvetica-Bold", 10)
            c.drawString(x_signer, y_th, "Signer")
            c.drawString(x_date, y_th, "Date")
            c.drawString(x_note, y_th, "Note")
            c.drawString(x_sig, y_th, "Signature")
            c.line(left, y_th - 6, right, y_th - 6)
            return y_th - table_header_h

        page_no = 1
        y = draw_page_header(page_no)
        c.setFont("Helvetica", 9)

        for s in sigs:
            if y - row_h < bottom:
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(left, bottom - 10, "Generated by NOC DMS Enterprise")
                c.showPage()
                page_no += 1
                y = draw_page_header(page_no)
                c.setFont("Helvetica", 9)

            c.drawString(x_signer, y, (s.user_id.name or "")[:35])
            dt_txt = fields.Datetime.to_string(s.signature_date) if s.signature_date else ""
            c.drawString(x_date, y, dt_txt[:19])
            c.drawString(x_note, y, (s.note or "")[:22])

            if s.signature_image:
                try:
                    img = ImageReader(io.BytesIO(base64.b64decode(s.signature_image)))
                    c.drawImage(img, x_sig, y - 12, width=sig_w, height=sig_h, mask="auto")
                except Exception:
                    c.drawString(x_sig, y, "[bad image]")

            c.setStrokeColorRGB(0.85, 0.85, 0.85)
            c.line(left, y - 18, right, y - 18)
            c.setStrokeColorRGB(0, 0, 0)
            y -= row_h

        c.setFont("Helvetica-Oblique", 9)
        c.drawString(left, bottom - 10, "Generated by NOC DMS Enterprise")
        c.save()
        buf.seek(0)
        return buf.getvalue()

    def _build_stamped_pdf(self, pdf_bytes, signature_png, signer_name, signed_dt, doc_no):
        try:
            from pypdf import PdfReader, PdfWriter
            from reportlab.pdfgen import canvas
        except Exception as exc:
            raise UserError(_("PDF stamping requires python packages 'pypdf' and 'reportlab'.")) from exc

        reader = PdfReader(io.BytesIO(pdf_bytes))
        writer = PdfWriter()
        level = self.confidentiality_level or "internal"
        wm_text = None
        if level == "confidential":
            wm_text = "CONFIDENTIAL"
        elif level == "secret":
            wm_text = "TOP SECRET"

        def _wm_overlay(page_w, page_h):
            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=(page_w, page_h))
            if wm_text:
                c.saveState()
                c.setFont("Helvetica-Bold", 60)
                try:
                    c.setFillAlpha(0.12)
                except Exception:
                    pass
                c.translate(page_w / 2, page_h / 2)
                c.rotate(35)
                c.drawCentredString(0, 0, wm_text)
                c.restoreState()
            c.save()
            buf.seek(0)
            return PdfReader(buf).pages[0]

        def _is_signature_page(page):
            try:
                txt = page.extract_text() or ""
                return "NOC_DMS_SIGNATURE_PAGE" in txt
            except Exception:
                return False

        for page in reader.pages:
            if _is_signature_page(page):
                continue
            w = float(page.mediabox.width)
            h = float(page.mediabox.height)
            if wm_text:
                page.merge_page(_wm_overlay(w, h))
            writer.add_page(page)

        sig_pages_pdf = self._build_signature_page_pdf(doc_no=doc_no)
        sig_reader = PdfReader(io.BytesIO(sig_pages_pdf))
        for p in sig_reader.pages:
            writer.add_page(p)

        out = io.BytesIO()
        writer.write(out)
        return out.getvalue()

    def _stamp_pdf_after_sign(self, signature_rec):
        self.ensure_one()
        self._backup_original_attachment()
        base_pdf = self._get_base_pdf_bytes()
        if not base_pdf:
            return
        signed_pdf = self._build_stamped_pdf(
            pdf_bytes=base_pdf,
            signature_png=base64.b64decode(signature_rec.signature_image),
            signer_name=signature_rec.user_id.name,
            signed_dt=signature_rec.signature_date or fields.Datetime.now(),
            doc_no=self.document_number or self.name,
        )
        base_name = self.original_filename or self.filename or f"{self.document_number or 'DOC'}.pdf"
        new_name = base_name[:-4] + "-SIGNED.pdf" if base_name.lower().endswith(".pdf") else base_name + "-SIGNED.pdf"
        self.with_context(allow_signed_edit=True).write({
            "file": base64.b64encode(signed_pdf),
            "filename": new_name,
        })

    def action_rebuild_signed_pdf(self):
        self.ensure_one()
        base_pdf = self._get_base_pdf_bytes()
        if not base_pdf:
            return False
        signed_pdf = self._build_stamped_pdf(
            pdf_bytes=base_pdf,
            signature_png=b"",
            signer_name="",
            signed_dt=fields.Datetime.now(),
            doc_no=self.document_number or self.name,
        )
        base_name = self.original_filename or self.filename or f"{self.document_number or 'DOC'}.pdf"
        new_name = base_name[:-4] + "-SIGNED.pdf" if base_name.lower().endswith(".pdf") else base_name + "-SIGNED.pdf"
        self.with_context(allow_signed_edit=True).write({
            "file": base64.b64encode(signed_pdf),
            "filename": new_name,
        })
        self._create_audit_log(action="rebuild_signed_pdf", notes="Signed PDF rebuilt from ORIGINAL base file.")
        return True
