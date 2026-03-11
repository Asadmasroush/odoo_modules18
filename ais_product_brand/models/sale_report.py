# -*- coding: utf-8 -*-

from odoo import models, fields


class SaleReport(models.Model):
    """
    Extends sale.report to include product brand information
    in sales analysis, pivot tables, and graph views.
    """
    _inherit = 'sale.report'

    product_brand_id = fields.Many2one(
        comodel_name='product.manufacturer',
        string='Product Brand',
        readonly=True,
        help='Brand/Manufacturer of the product for analytics'
    )

    def _select_additional_fields(self):
        """
        Extend the SELECT clause to include brand information
        from the product template through sale order lines.
        """
        result = super()._select_additional_fields()
        result['product_brand_id'] = "t.manufacturer_id"
        return result



    def _group_by_sale(self):
        """
        Extend the GROUP BY clause to include brand field
        for proper aggregation in reports.
        """
        group_by_str = super()._group_by_sale()
        group_by_str += ", t.manufacturer_id"
        return group_by_str

