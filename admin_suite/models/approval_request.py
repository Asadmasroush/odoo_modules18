from odoo import models, fields, api, _
from odoo.exceptions import UserError

class OrgApprovalRequest(models.Model):
    _name = "org.approval.request"
    _description = "Approval Request"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char(default=lambda self: _("New"), required=True, tracking=True)

    request_type = fields.Selection([
        ("transfer_internal", "Internal Transfer"),
        ("transfer_between_branches", "Between Branches Transfer"),
        ("leave", "Leave"),
        ("stock_issue", "Stock Issue"),
        ("archive", "Archiving"),
        ("other", "Other"),
    ], required=True, tracking=True)

    employee_id = fields.Many2one("hr.employee", tracking=True)
    department_id = fields.Many2one("hr.department", tracking=True)
    branch_id = fields.Many2one("org.branch", tracking=True)

    # Direct manager user is computed from employee manager
    manager_user_id = fields.Many2one("res.users", compute="_compute_manager_user", store=True, tracking=True)

    @api.depends("employee_id", "employee_id.parent_id.user_id")
    def _compute_manager_user(self):
        for rec in self:
            rec.manager_user_id = rec.employee_id.parent_id.user_id if (rec.employee_id and rec.employee_id.parent_id) else False

    # Receiving side
    target_branch_id = fields.Many2one("org.branch", string="Target Branch", tracking=True)
    target_department_id = fields.Many2one("hr.department", string="Target Department", tracking=True)
    target_manager_id = fields.Many2one("res.users", string="Target Manager Approver", tracking=True)

    # GM Approver (default from company settings)
    gm_user_id = fields.Many2one(
        "res.users",
        string="GM Approver",
        tracking=True,
        default=lambda self: self.env.company.default_gm_user_id,
        help="GM user who will approve at GM stage. Default comes from Company Settings."
    )

    state = fields.Selection([
        ("draft", "Draft"),
        ("manager", "Direct Manager Approval"),
        ("target_manager", "Target Manager Approval"),
        ("gm", "General Manager Approval"),
        ("done", "Approved"),
        ("rejected", "Rejected"),
    ], default="draft", tracking=True)

    locked = fields.Boolean(string="Locked", default=False, tracking=True)
    note = fields.Text()

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"].next_by_code("org.approval.request") or _("New")
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = seq
        return super().create(vals_list)

    # ---------- security helpers ----------
    def _ensure_not_locked(self):
        for rec in self:
            if rec.locked:
                raise UserError(_("This request is locked after final decision."))

    def _ensure_is_manager(self):
        for rec in self:
            if self.env.user.has_group("admin_suite.group_noc_admin"):
                return
            if not rec.manager_user_id or rec.manager_user_id.id != self.env.user.id:
                raise UserError(_("Only the direct manager can approve this step."))

    def _ensure_is_target_manager(self):
        for rec in self:
            if self.env.user.has_group("admin_suite.group_noc_admin"):
                return
            if not rec.target_manager_id or rec.target_manager_id.id != self.env.user.id:
                raise UserError(_("Only the target manager can approve this step."))

    def _ensure_is_gm_user(self):
        for rec in self:
            if self.env.user.has_group("admin_suite.group_noc_admin"):
                return
            if not rec.gm_user_id:
                raise UserError(_("GM Approver is not set on this request."))
            if rec.gm_user_id.id != self.env.user.id:
                raise UserError(_("Only the selected GM Approver can approve this step."))

    def write(self, vals):
        if any(k not in ("state", "locked", "message_follower_ids", "activity_ids") for k in vals.keys()):
            self._ensure_not_locked()
        return super().write(vals)

    # ---------- activities ----------
    def _schedule_todo(self, user, summary):
        if not user:
            return
        todo_type = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not todo_type:
            return
        for rec in self:
            rec.activity_schedule(
                activity_type_id=todo_type.id,
                user_id=user.id,
                summary=summary,
                note=rec.note or "",
            )

    def _done_activities(self):
        for rec in self:
            acts = rec.activity_ids.filtered(lambda a: a.user_id.id == self.env.user.id)
            if acts:
                acts.action_done()

    # ---------- onchange ----------
    @api.onchange("target_department_id")
    def _onchange_target_department_autofill(self):
        for rec in self:
            if rec.request_type != "transfer_between_branches":
                continue

            dep = rec.target_department_id
            if not dep:
                rec.target_manager_id = False
                return

            # Auto-fill target branch from department
            if dep.noc_branch_id:
                rec.target_branch_id = dep.noc_branch_id

            # Auto-fill target manager from department manager chain
            rec.target_manager_id = False
            manager_emp = dep.manager_id
            if manager_emp and manager_emp.user_id:
                rec.target_manager_id = manager_emp.user_id
                return

            parent = dep.parent_id
            while parent:
                if parent.manager_id and parent.manager_id.user_id:
                    rec.target_manager_id = parent.manager_id.user_id
                    return
                parent = parent.parent_id

    @api.onchange("target_branch_id")
    def _onchange_target_branch_domain(self):
        for rec in self:
            if rec.request_type != "transfer_between_branches":
                continue

            if rec.target_department_id and rec.target_department_id.noc_branch_id != rec.target_branch_id:
                rec.target_department_id = False
                rec.target_manager_id = False

            domain = []
            if rec.target_branch_id:
                domain = [("noc_branch_id", "=", rec.target_branch_id.id)]
            return {"domain": {"target_department_id": domain}}

    # ---------- workflow actions ----------
    def action_submit(self):
        self._ensure_not_locked()
        for rec in self:
            if rec.request_type == "transfer_between_branches":
                if not rec.employee_id:
                    raise UserError(_("Employee is required."))
                if not rec.manager_user_id:
                    raise UserError(_("Employee direct manager is not set (employee.parent_id.user_id)."))
                if not rec.target_branch_id:
                    raise UserError(_("Target Branch is required."))
                if not rec.target_department_id:
                    raise UserError(_("Target Department is required."))
                if not rec.target_manager_id:
                    raise UserError(_("Target Manager Approver is not set. Please set Department Manager (with user) on the receiving department, or choose Target Manager manually."))
                if not rec.gm_user_id:
                    raise UserError(_("GM Approver is required. Set it in Settings or on the request."))

            rec.state = "manager"
            rec._schedule_todo(rec.manager_user_id, _("Approval needed: Direct Manager"))

    def action_direct_manager_approve(self):
        for rec in self:
            rec._ensure_is_manager()
            rec._done_activities()
            if rec.request_type == "transfer_between_branches":
                rec.state = "target_manager"
                rec._schedule_todo(rec.target_manager_id, _("Approval needed: Target Manager"))
            else:
                rec.state = "gm"
                if rec.gm_user_id:
                    rec._schedule_todo(rec.gm_user_id, _("Approval needed: GM"))

    def action_target_manager_approve(self):
        for rec in self:
            if rec.request_type != "transfer_between_branches":
                raise UserError(_("This step is only for between-branches transfer."))
            rec._ensure_is_target_manager()
            rec._done_activities()
            rec.state = "gm"
            rec._schedule_todo(rec.gm_user_id, _("Approval needed: GM"))

    def action_gm_approve(self):
        for rec in self:
            rec._ensure_is_gm_user()
            rec._done_activities()
            rec.state = "done"
            rec.locked = True

            # Update employee file after final approval
            if rec.request_type == "transfer_between_branches" and rec.employee_id:
                rec.employee_id.write({
                    "noc_branch_id": rec.target_branch_id.id,
                    "department_id": rec.target_department_id.id,
                })

    def action_reject(self):
        for rec in self:
            rec.state = "rejected"
            rec.locked = True
