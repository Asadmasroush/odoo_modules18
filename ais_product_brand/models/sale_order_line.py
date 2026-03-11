# -*- coding: utf-8 -*-

from odoo import models, fields


class SaleOrderLine(models.Model):
    """
    Extends sale.order.line to include product brand information
    for easy identification and tracking in sales orders.
    """
    _inherit = 'sale.order.line'

    product_brand_id = fields.Many2one(
        comodel_name='product.manufacturer',
        string='Brand',
        related='product_id.manufacturer_id',
        store=True,
        readonly=True,
        help='Brand/Manufacturer of the product'
    )

    # product_brand_name = fields.Char(
    #     string='Brand Name',
    #     related='product_brand_id.name',
    #     store=True,
    #     readonly=True,
    #     help='Name of the product brand for quick reference'
    # )
