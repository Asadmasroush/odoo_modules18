from odoo import models, fields, api, _


class DMSFolder(models.Model):
    _name = "noc.dms.folder"
    _description = "DMS Folder"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _parent_store = True
    _order = "complete_name"

    name = fields.Char(string="Folder Name", required=True, tracking=True)
    active = fields.Boolean(default=True)
    parent_id = fields.Many2one("noc.dms.folder", string="Parent Folder", index=True, ondelete="restrict")
    parent_path = fields.Char(index=True)
    child_ids = fields.One2many("noc.dms.folder", "parent_id", string="Subfolders")
    complete_name = fields.Char(string="Full Path", compute="_compute_complete_name", store=True, index=True)
    department = fields.Char(string="Department", tracking=True)
    branch = fields.Char(string="Branch", tracking=True)
    inherit_acl = fields.Boolean(default=True, tracking=True, string="Inherit Permissions")
    document_ids = fields.One2many("noc.dms.document", "folder_id", string="Documents")
    documents_count = fields.Integer(compute="_compute_counts", string="Documents")

    @api.depends("document_ids")
    def _compute_counts(self):
        for rec in self:
            rec.documents_count = len(rec.document_ids)

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for rec in self:
            rec.complete_name = f"{rec.parent_id.complete_name} / {rec.name}" if rec.parent_id else rec.name

    def action_break_inheritance(self):
        self.write({"inherit_acl": False})

    def action_enable_inheritance(self):
        self.write({"inherit_acl": True})

    def action_rebuild_document_shares(self):
        self.ensure_one()
        self.message_post(body=_("Rebuild shares requested for this folder tree."))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Rebuild"),
                "message": _("Rebuild action logged. Shares engine placeholder executed."),
                "type": "success",
                "sticky": False,
            }
        }
