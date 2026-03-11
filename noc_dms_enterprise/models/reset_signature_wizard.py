from odoo import models, fields, _
from odoo.exceptions import UserError


class DMSResetSignatureWizard(models.TransientModel):
    _name = "noc.dms.reset.signature.wizard"
    _description = "Reset Signatures Wizard"

    document_id = fields.Many2one("noc.dms.document", required=True)
    reason = fields.Text(string="Reason", required=True)

    def action_confirm_reset(self):
        self.ensure_one()
        doc = self.document_id
        if not self.reason or not self.reason.strip():
            raise UserError(_("Reason is required."))
        doc.signature_ids.unlink()
        doc.with_context(allow_signed_edit=True).write({"state": "draft"})
        if doc.original_attachment_id and doc.original_attachment_id.datas:
            doc.with_context(allow_signed_edit=True).write({
                "file": doc.original_attachment_id.datas,
                "filename": doc.original_filename or doc.filename,
            })
        body = _("All signatures were reset by %s.<br/><b>Reason:</b><br/>%s") % (self.env.user.name, self.reason)
        doc.message_post(body=body)
        doc._create_audit_log(action="reset_signature", reason=self.reason, notes=f"Reset by {self.env.user.name}")
        return {"type": "ir.actions.act_window_close"}
