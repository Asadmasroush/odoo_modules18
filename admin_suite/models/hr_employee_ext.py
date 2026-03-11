from odoo import models, fields, api
from odoo.exceptions import ValidationError

class HrEmployee(models.Model):
    _inherit = "hr.employee"

    emp_no = fields.Char(string="Unified Employee No.", index=True)
    noc_branch_id = fields.Many2one("org.branch", string="Branch")

    _sql_constraints = [
        ("emp_no_unique", "unique(emp_no)", "Employee No. must be unique!"),
    ]

    @api.constrains("emp_no")
    def _check_emp_no(self):
        for rec in self:
            if rec.emp_no and len(rec.emp_no.strip()) < 3:
                raise ValidationError("Employee No. seems too short.")
