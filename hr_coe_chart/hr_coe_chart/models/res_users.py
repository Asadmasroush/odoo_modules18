# -*- coding: utf-8 -*-

from odoo import fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    child_coachee_ids = fields.One2many(related='employee_id.child_coachee_ids', readonly=True)
    employee_coach_id = fields.Many2one(related='employee_id.coach_id', readonly=False, related_sudo=False)
