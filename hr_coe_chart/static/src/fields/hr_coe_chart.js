/** @odoo-module */

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { usePopover } from "@web/core/popover/popover_hook";
import { onCoeSubRedirect } from './hooks';
import { Component, onWillStart, onWillRender, useState } from "@odoo/owl";

class HrCoeChartPopover extends Component {
    setup() {
        super.setup();

        this.rpc = useService('rpc');
        this.orm = useService('orm');
        this.actionService = useService("action");
        this._onCoeSubRedirect = onCoeSubRedirect();
    }

    /**
     * Redirect to the employee form view.
     *
     * @private
     * @param {MouseEvent} event
     * @returns {Promise} action loaded
     */
    async _onEmployeeRedirect(employeeId) {
        const action = await this.orm.call('hr.employee', 'get_formview_action', [employeeId]);
        this.actionService.doAction(action); 
    }
}

HrCoeChartPopover.template = 'hr_coe_chart.hr_coe_chart_emp_popover';

export class HrCoeChart extends Component {
    setup() {
        super.setup();

        this.rpc = useService('rpc');
        this.orm = useService('orm');
        this.actionService = useService("action");
        this.user = useService("user");
        this.popover = usePopover(HrCoeChartPopover);

        this.state = useState({'employee_id': null});
        this.lastCoach = null;
        this._onCoeSubRedirect = onCoeSubRedirect();

        onWillStart(this.handleComponentUpdate.bind(this));
        onWillRender(this.handleComponentUpdate.bind(this));
    }

    /**
     * Called on start and on render
     */
    async handleComponentUpdate() {
        this.employee = this.props.record.data;
        // the widget is either dispayed in the context of a hr.employee form or a res.users form
        this.state.employee_id = this.employee.employee_ids !== undefined ? this.employee.employee_ids.resIds[0] : this.props.record.resId;
        const coach = this.employee.coach_id || this.employee.employee_coach_id;
        const forceReload = this.lastRecord !== this.props.record || this.lastCoach != coach;
        this.lastCoach = coach;
        this.lastRecord = this.props.record;
        await this.fetchEmployeeData(this.state.employee_id, forceReload);
    }

    async fetchEmployeeData(employeeId, force = false) {
        if (!employeeId) {
            this.coaches = [];
            this.coachees = [];
            if (this.view_employee_id) {
                this.render(true);
            }
            this.view_employee_id = null;
        } else if (employeeId !== this.view_employee_id || force) {
            this.view_employee_id = employeeId;
            let coeData = await this.rpc(
                '/hr_coe_chart/get_coe_chart',
                {
                    employee_id: employeeId,
                    context: this.user.context,
                }
            );
            if (Object.keys(coeData).length === 0) {
                coeData = {
                    coaches: [],
                    coachees: [],
                }
            }
            this.coaches = coeData.coaches;
            this.coachees = coeData.coachees;
            this.coaches_more = coeData.coaches_more;
            this.self = coeData.self;
            this.render(true);
        }
    }

    _onOpenPopover(event, employee) {
        this.popover.open(event.currentTarget, { employee });
    }

    /**
     * Redirect to the employee form view.
     *
     * @private
     * @param {MouseEvent} event
     * @returns {Promise} action loaded
     */
    async _onEmployeeRedirect(employeeId) {
        const action = await this.orm.call('hr.employee', 'get_formview_action', [employeeId]);
        this.actionService.doAction(action); 
    }

    async _onEmployeeMoreCoach(coachId) {
        await this.fetchEmployeeData(coachId);
        this.state.employee_id = coachId;
    }
}

HrCoeChart.template = 'hr_coe_chart.hr_coe_chart';

export const hrCoeChart = {
    component: HrCoeChart,
};

registry.category("fields").add("hr_coe_chart", hrCoeChart);
