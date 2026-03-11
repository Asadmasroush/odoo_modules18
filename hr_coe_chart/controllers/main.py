# -*- coding: utf-8 -*-

from odoo import http, _
from odoo.exceptions import AccessError
from odoo.http import request


class HrCoeChartController(http.Controller):
    _coaches_level = 5  # Similar to _managers_level in hr_org_chart

    def _check_employee(self, employee_id, **kw):
        if not employee_id:  # to check
            return None
        employee_id = int(employee_id)

        context = kw.get('context', request.env.context)
        if 'allowed_company_ids' in context:
            cids = context['allowed_company_ids']
        else:
            cids = [request.env.company.id]

        Employee = request.env['hr.employee.public'].with_context(allowed_company_ids=cids)
        # check and raise
        if not Employee.check_access_rights('read', raise_exception=False):
            return None
        try:
            Employee.browse(employee_id).check_access_rule('read')
        except AccessError:
            return None
        else:
            return Employee.browse(employee_id)

    def _prepare_employee_data(self, employee):
        job = employee.sudo().job_id
        return dict(
            id=employee.id,
            name=employee.name,
            link='/mail/view?model=%s&res_id=%s' % ('hr.employee.public', employee.id,),
            job_id=job.id,
            job_name=job.name or '',
            job_title=employee.job_title or '',
            direct_coached_count=len(employee.child_coachee_ids - employee), # Direct coached employees
            indirect_coached_count=employee.coached_all_count, # Indirect coached employees
        )

    @http.route('/hr_coe_chart/get_redirect_model', type='json', auth='user')
    def get_redirect_model(self):
        if request.env['hr.employee'].check_access_rights('read', raise_exception=False):
            return 'hr.employee'
        return 'hr.employee.public'

    @http.route('/hr_coe_chart/get_coe_chart', type='json', auth='user')
    def get_coe_chart(self, employee_id, **kw):
        employee = self._check_employee(employee_id, **kw)
        if not employee:
            return {
                'coaches': [],
                'coachees': [],
            }

        # Compute employee data for CoE chart
        coaches, current = request.env['hr.employee.public'].sudo(), employee.sudo()
        while current.coach_id and len(coaches) < self._coaches_level + 1 and current != current.coach_id:
            coaches += current.coach_id
            current = current.coach_id

        values = dict(
            self=self._prepare_employee_data(employee),
            coaches=[
                self._prepare_employee_data(coach)
                for idx, coach in enumerate(coaches)
                if idx < self._coaches_level
            ],
            coaches_more=len(coaches) > self._coaches_level,
            coachees=[self._prepare_employee_data(coachee) for coachee in employee.child_coachee_ids if coachee != employee],
        )
        values['coaches'].reverse()
        return values

    @http.route('/hr_coe_chart/get_coachees', type='json', auth='user')
    def get_coachees(self, employee_id, coachees_type=None, **kw):
        employee = self._check_employee(employee_id, **kw)
        if not employee:
            return {}

        if coachees_type == 'direct':
            res = (employee.child_coachee_ids - employee).ids
        elif coachees_type == 'indirect':
            res = (employee.coached_ids - employee.child_coachee_ids).ids
        else:
            res = employee.coached_ids.ids

        return res
