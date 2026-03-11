from odoo import models, fields, _
from odoo.exceptions import UserError


class DMSSignatureWizard(models.TransientModel):
    _name = "noc.dms.signature.wizard"
    _description = "DMS Signature Wizard"

    document_id = fields.Many2one("noc.dms.document", required=True)
    signer_id = fields.Many2one("res.users", default=lambda self: self.env.user, required=True)
    signature_image = fields.Binary(string="Signature", required=True)
    note = fields.Char(string="Note")

    def action_sign(self):
        self.ensure_one()
        doc = self.document_id
        if not self.signature_image:
            raise UserError(_("Please provide a signature."))
        if doc.required_signer_ids and self.signer_id not in doc.required_signer_ids:
            raise UserError(_("You are not listed as a required signer for this document."))
        already = doc.signature_ids.filtered(lambda s: s.user_id.id == self.signer_id.id and s.status == "signed")
        if already:
            raise UserError(_("You already signed this document."))
        if doc.signature_mode == "sequential" and doc.required_signer_ids:
            signed_users = doc.signature_ids.filtered(lambda s: s.status == "signed").mapped("user_id")
            pending = doc.required_signer_ids - signed_users
            if pending and pending[0].id != self.signer_id.id:
                raise UserError(_("Sequential signing is enabled. Next signer is: %s") % pending[0].name)
        next_seq = len(doc.signature_ids.filtered(lambda s: s.status == "signed")) + 1
        sig = self.env["noc.dms.signature"].create({
            "document_id": doc.id,
            "user_id": self.signer_id.id,
            "signature_image": self.signature_image,
            "note": self.note,
            "status": "signed",
            "sequence": next_seq,
        })
        doc._stamp_pdf_after_sign(sig)
        if doc.required_signer_ids:
            signed_users = doc.signature_ids.filtered(lambda s: s.status == "signed").mapped("user_id")
            pending = doc.required_signer_ids - signed_users
            doc.write({"state": "signed" if not pending else "approved"})
        else:
            doc.write({"state": "signed"})
        doc.message_post(body=_("Document signed by %s.") % self.signer_id.name)
        doc._create_audit_log(action="sign", notes=f"Signed by {self.signer_id.name}")
        return {"type": "ir.actions.act_window_close"}
