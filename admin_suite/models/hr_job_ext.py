from odoo import models, fields

class HrJob(models.Model):
    _inherit = "hr.job"

    job_category = fields.Selection([
        ("leadership", "Leadership"),
        ("consultant", "Consultant"),
        ("expert", "Expert"),
        ("researcher", "Researcher"),
        ("executive", "Executive/Technical"),
    ], string="Job Category", default="executive", required=True)

    job_level = fields.Char(string="Level/Grade")
