from odoo import models, fields


class DMSSignature(models.Model):
    _name = "noc.dms.signature"
    _description = "DMS Signature"
    _order = "signature_date desc, id desc"

    document_id = fields.Many2one("noc.dms.document", required=True, ondelete="cascade", index=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, index=True)
    signature_image = fields.Binary(string="Signature", required=True, attachment=True)
    signature_date = fields.Datetime(default=fields.Datetime.now, required=True, index=True)
    status = fields.Selection([
        ("signed", "Signed"),
        ("rejected", "Rejected"),
    ], default="signed", required=True)
    sequence = fields.Integer(default=1, index=True)
    note = fields.Char(string="Note")
