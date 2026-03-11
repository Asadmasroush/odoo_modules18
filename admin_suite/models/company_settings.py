from odoo import models, fields

class ResCompany(models.Model):
    _inherit = "res.company"

    default_gm_user_id = fields.Many2one(
        "res.users",
        string="Default GM Approver",
        help="Default GM user for approvals (Between Branches Transfer)."
    )

class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    default_gm_user_id = fields.Many2one(
        "res.users",
        related="company_id.default_gm_user_id",
        readonly=False
    )
