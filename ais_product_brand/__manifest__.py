# -*- coding: utf-8 -*-
#################################################################################
# Author      : AVERIANS (<https://www.averians.com/>)
# Copyright(c): 2017-Present AVERIANS.
# All Rights Reserved.
#
#
#
# This program is copyright property of the author mentioned above.
# You can`t redistribute it and/or modify it.
#
#
# You should have received a copy of the License along with this program.
# If not, see <https://www.averians.com/>
#################################################################################

{
    "name": "Product Brand Management | Product Brand for Odoo | Odoo Product Brand | Products Brand in Odoo | Product Brand",
    "summary": """
        This module allows the odo users to manage and organize products by brand names with advanced filtering.
    """,
    "version": "18.0.1.0.0",
    "description": """
        This module allows the odo users to manage and organize products by brand names with advanced filtering.


        * Create and manage product brands
        * Assign brands to products
        * Filter and group products by brand
        * View brand information on product forms
        * Track brand-wise product inventory
        * Multi-company support
    """,    
    "author": "AVERIANS",
    "maintainer": "AVERIANS",
    "license" :  "Other proprietary",
    "website": "https://www.averians.com",
    "images": ["images/ais_product_brand.png"],
    "category": "Extra Tools",
    "depends": [
        "product",
        "stock",
        "mail",
        "sale",
        "sale_management",
    ],
    "demo": [
        "demo/demo_data.xml",
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/manufacturer_views.xml",
        "views/product_template_views.xml",
        "views/product_product_views.xml",
        "views/sale_order_views.xml",
        "views/sale_report_views.xml",
        "views/menu_views.xml",
        "wizard/product_manufacturer_wizard_views.xml",
    ],
    "assets": {
        
    },
    "installable": True,
    "application": True,
}
