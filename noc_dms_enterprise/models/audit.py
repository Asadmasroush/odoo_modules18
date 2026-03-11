from odoo import models, fields


class DMSAudit(models.Model):
    _name = "noc.dms.audit"
    _description = "DMS Audit Log"
    _order = "create_date desc"

    document_id = fields.Many2one("noc.dms.document", string="Document", index=True, ondelete="set null")
    user_id = fields.Many2one("res.users", string="User", default=lambda self: self.env.user, index=True)
    action = fields.Selection([
        ("view", "View"),
        ("download", "Download"),
        ("upload", "Upload"),
        ("delete", "Delete"),
        ("sign", "Sign"),
        ("reset_signature", "Reset Signatures"),
        ("upload_original", "Upload ORIGINAL"),
        ("rebuild_signed_pdf", "Rebuild Signed PDF"),
        ("lock_violation", "Locked Document Modification Attempt"),
    ], required=True, index=True)
    reason = fields.Text(string="Reason")
    notes = fields.Text(string="Notes")
    ip_address = fields.Char(string="IP Address")
