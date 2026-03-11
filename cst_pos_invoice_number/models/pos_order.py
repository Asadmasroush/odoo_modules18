# -*- coding: utf-8 -*-

from odoo import fields, models


class PosOrder(models.Model):
    _inherit = 'pos.order'

    def get_invoice_name(self):
        return self.account_move.name
