from odoo import models, fields

class HrDepartment(models.Model):
    _inherit = "hr.department"

    noc_branch_id = fields.Many2one("org.branch", string="Branch")
    manager_id = fields.Many2one("hr.employee", string="Department Manager")

    entity_type = fields.Selection([
        ("main_admin", "Main Administration"),
        ("department", "Department"),
        ("section", "Section"),
        ("center", "Business Center"),
        ("incubator", "Incubator"),
        ("office", "Office"),
    ], string="Entity Type", default="department", required=True)
