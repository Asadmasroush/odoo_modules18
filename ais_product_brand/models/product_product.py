# -*- coding: utf-8 -*-

from odoo import api, fields, models, _

class ProductProduct(models.Model):
    """Extend product variant with brand/manufacturer information"""
    
    _inherit = 'product.product'

    manufacturer_id = fields.Many2one(
        comodel_name='product.manufacturer',
        string='Brand',
        tracking=True,
        ondelete='restrict',
        index=True,
        help="Select the brand/manufacturer of this product variant"
    )

    manufacturer_name = fields.Char(
        related='manufacturer_id.name',
        string='Brand Name',
        store=True,
        readonly=True,
        index=True,
        translate=True
    )

    manufacturer_logo = fields.Image(
        related='manufacturer_id.logo',
        string='Brand Logo',
        readonly=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to inherit brand from template if not set"""
        for vals in vals_list:
            if 'manufacturer_id' not in vals and 'product_tmpl_id' in vals:
                template = self.env['product.template'].browse(vals['product_tmpl_id'])
                if template.manufacturer_id:
                    vals['manufacturer_id'] = template.manufacturer_id.id
        return super(ProductProduct, self).create(vals_list)
