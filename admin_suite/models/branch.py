from odoo import models, fields

class OrgBranch(models.Model):
    _name = "org.branch"
    _description = "Branch"

    name = fields.Char(required=True)
    code = fields.Char()
    active = fields.Boolean(default=True)
