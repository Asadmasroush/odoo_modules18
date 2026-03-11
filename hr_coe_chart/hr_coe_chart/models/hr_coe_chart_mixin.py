# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class HrEmployeeBase(models.AbstractModel):
    _inherit = "hr.employee.base"

    coached_all_count = fields.Integer(
        'Indirect Coached Employees Count',
        compute='_compute_coachees', recursive=True, store=False)
    coached_count = fields.Integer(
        'Direct Coached Employees Count',
        compute='_compute_coached_count', recursive=True,
        compute_sudo=True,
    )

    def _get_coachees(self, parents=None):
        """
        Helper function to compute coached_ids.
        This is analogous to _get_subordinates in hr_org_chart.
        """
        if not parents:
            parents = self.env[self._name]

        indirect_coachees = self.env[self._name]
        parents |= self
        direct_coachees = self.child_coachee_ids - parents
        child_coachees = direct_coachees._get_coachees(parents=parents) if direct_coachees else self.browse()
        indirect_coachees |= child_coachees
        return indirect_coachees | direct_coachees

    @api.depends('child_coachee_ids', 'child_coachee_ids.coached_all_count')
    def _compute_coachees(self):
        for employee in self:
            employee.coached_ids = employee._get_coachees()
            employee.coached_all_count = len(employee.coached_ids)

    @api.depends_context('uid', 'company')
    @api.depends('coach_id')
    def _compute_is_coachee(self):
        coachees = self.env.user.employee_id.coached_ids
        if not coachees:
            self.is_coachee = False
        else:
            for employee in self:
                employee.is_coachee = employee.id in coachees.ids

    def _search_is_coachee(self, operator, value):
        if operator not in ('=', '!=') or not isinstance(value, bool):
            raise UserError(_('Operation not supported'))
        if not value:
            operator = '!=' if operator == '=' else '='
        if not self.env.user.employee_id.coached_ids:
            return [('id', operator, self.env.user.employee_id.id)]
        return (['!'] if operator == '!=' else []) + [('id', 'in', self.env.user.employee_id.coached_ids.ids)]

    def _compute_coached_count(self):
        employee_read_group = self._read_group(
            [('coach_id', 'in', self.ids)],
            ['coach_id'],
            ['id:count'],
        )
        coached_count_per_coach_id = dict(employee_read_group)
        for employee in self:
            employee.coached_count = coached_count_per_coach_id.get(employee._origin, 0)