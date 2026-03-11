# -*- coding: utf-8 -*-

from odoo import api, fields, models, _

class ProductTemplate(models.Model):
    """Extend product template with brand/manufacturer information"""
    
    _inherit = 'product.template'

    manufacturer_id = fields.Many2one(
        comodel_name='product.manufacturer',
        string='Brand',
        tracking=True,
        ondelete='restrict',
        index=True,
        help="Select the brand/manufacturer of this product"
    )
    
    manufacturer_name = fields.Char(
        related='manufacturer_id.name',
        string='Brand Name',
        store=True,
        readonly=True,
        index=True,translate=True
    )
    
    manufacturer_logo = fields.Image(
        related='manufacturer_id.logo',
        string='Brand Logo',
        readonly=True
    )
    
    manufacturer_website = fields.Char(
        related='manufacturer_id.website_url',
        string='Brand Website',
        readonly=True
    )

    @api.onchange('manufacturer_id')
    def _onchange_manufacturer_id(self):
        """Propagate brand to all variants when changed"""
        if self.manufacturer_id:
            for variant in self.product_variant_ids:
                variant.manufacturer_id = self.manufacturer_id.id

    def write(self, vals):
        """Override write to sync brand to variants"""
        res = super(ProductTemplate, self).write(vals)
        if 'manufacturer_id' in vals:
            manufacturer_id = vals.get('manufacturer_id')
            for template in self:
                template.product_variant_ids.write({
                    'manufacturer_id': manufacturer_id
                })
        return res

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to sync brand to variants"""
        templates = super(ProductTemplate, self).create(vals_list)
        for template in templates:
            if template.manufacturer_id:
                template.product_variant_ids.write({
                    'manufacturer_id': template.manufacturer_id.id
                })
        return templates
