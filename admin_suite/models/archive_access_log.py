from odoo import models, fields

class OrgArchiveAccessLog(models.Model):
    _name = "org.archive.access.log"
    _description = "Archive Access Log"
    _order = "create_date desc"

    archive_id = fields.Many2one("org.archive.document", required=True, ondelete="cascade")
    user_id = fields.Many2one("res.users", required=True)
    create_date = fields.Datetime(readonly=True)
