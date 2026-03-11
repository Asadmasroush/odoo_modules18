from odoo import models, fields, _
from odoo.exceptions import UserError

class OrgArchiveDocument(models.Model):
    _name = "org.archive.document"
    _description = "Archive Document"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(string="Title", required=True, tracking=True)
    ref_no = fields.Char(string="Reference No.", tracking=True)
    year = fields.Char(tracking=True)

    doc_type = fields.Selection([
        ("incoming", "Incoming Mail"),
        ("outgoing", "Outgoing Mail"),
        ("decision", "Administrative Decision"),
        ("minutes", "Meeting Minutes"),
        ("report", "Report"),
        ("other", "Other"),
    ], required=True, tracking=True)

    branch_id = fields.Many2one("org.branch", tracking=True)
    department_id = fields.Many2one("hr.department", tracking=True)
    section = fields.Char(tracking=True)

    confidentiality = fields.Selection([
        ("public", "Public"),
        ("internal", "Internal"),
        ("confidential", "Confidential"),
        ("high", "Highly Confidential"),
    ], default="internal", tracking=True)

    attachment_ids = fields.Many2many(
        "ir.attachment", "noc_archive_ir_attachment_rel",
        "archive_id", "attachment_id",
        string="Attachments"
    )

    ocr_text = fields.Text(string="OCR Text (Searchable)", help="Filled by OCR job/service")
    locked = fields.Boolean(default=False, tracking=True)

    def write(self, vals):
        if any(k not in ("message_follower_ids", "activity_ids") for k in vals.keys()):
            for rec in self:
                if rec.locked:
                    raise UserError(_("Document is locked."))
        return super().write(vals)

    def action_lock(self):
        self.locked = True

    def action_open(self):
        for rec in self:
            self.env["org.archive.access.log"].create({
                "archive_id": rec.id,
                "user_id": self.env.user.id,
            })
        return True
