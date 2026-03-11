from odoo import models, fields, _
from odoo.exceptions import UserError


class DMSOriginalUploadWizard(models.TransientModel):
    _name = "noc.dms.original.upload.wizard"
    _description = "Upload ORIGINAL PDF Wizard"

    document_id = fields.Many2one("noc.dms.document", required=True)
    original_file = fields.Binary(string="ORIGINAL PDF", required=True)
    original_filename = fields.Char(string="Filename", required=True)

    def action_upload_original(self):
        self.ensure_one()
        doc = self.document_id
        if not (self.original_filename or "").lower().endswith(".pdf"):
            raise UserError(_("Please upload a PDF file as ORIGINAL."))
        att_name = f"ORIGINAL - {doc.document_number or doc.name}"
        att = doc.original_attachment_id
        if att:
            att.write({
                "name": att_name,
                "datas": self.original_file,
                "mimetype": "application/pdf",
            })
        else:
            att = self.env["ir.attachment"].create({
                "name": att_name,
                "res_model": doc._name,
                "res_id": doc.id,
                "type": "binary",
                "datas": self.original_file,
                "mimetype": "application/pdf",
            })
        doc.write({
            "original_attachment_id": att.id,
            "original_filename": self.original_filename,
        })
        doc.action_rebuild_signed_pdf()
        doc.message_post(body=_("ORIGINAL file uploaded/updated by %s.") % self.env.user.name)
        doc._create_audit_log(action="upload_original", notes=f"ORIGINAL uploaded by {self.env.user.name}")
        return {"type": "ir.actions.act_window_close"}
