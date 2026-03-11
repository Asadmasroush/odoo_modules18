from odoo import models, fields


class DMSLetter(models.Model):
    _name = "noc.dms.letter"
    _description = "DMS Letter"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date desc, id desc"

    name = fields.Char(string="Title", required=True)
    letter_number = fields.Char(string="Letter Number")
    letter_type = fields.Selection([
        ("incoming", "Incoming"),
        ("outgoing", "Outgoing"),
        ("internal", "Internal"),
    ], required=True, default="incoming", tracking=True)
    sender = fields.Char(string="Sender")
    recipient = fields.Char(string="Recipient")
    subject = fields.Char(string="Subject")
    department = fields.Char(string="Department")
    date = fields.Date(string="Date", default=fields.Date.today)
    state = fields.Selection([
        ("draft", "Draft"),
        ("review", "In Review"),
        ("approved", "Approved"),
        ("archived", "Archived"),
    ], default="draft", tracking=True)
    document_id = fields.Many2one("noc.dms.document", string="Related Document")

    def action_review(self):
        self.write({"state": "review"})

    def action_approve(self):
        self.write({"state": "approved"})

    def action_archive(self):
        self.write({"state": "archived"})
