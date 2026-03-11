# -*- coding: utf-8 -*-

from odoo import fields, models


class Employee(models.Model):
    _inherit = "hr.employee"

    coached_ids = fields.One2many('hr.employee', compute='_compute_coachees', string='Direct and indirect coachee')
    child_coachee_ids = fields.One2many('hr.employee', 'coach_id', string='Direct subordinates')
    is_coachee = fields.Boolean(compute="_compute_is_coachee", search="_search_is_coachee")


class HrEmployeePublic(models.Model):
    _inherit = "hr.employee.public"

    coached_ids = fields.One2many('hr.employee.public', compute='_compute_coachees', string='Direct and indirect coachee')
    child_coachee_ids = fields.One2many('hr.employee.public', 'coach_id', string='Direct coachees', readonly=True)
    is_coachee = fields.Boolean(compute="_compute_is_coachee", search="_search_is_coachee")