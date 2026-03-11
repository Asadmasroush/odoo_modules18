# -*- coding: utf-8 -*-

{
    "name": "POS Invoice Number on Receipt",
    "summary": "Automatically print the generated invoice number on POS receipts",
    "description": """
        This module enhances Odoo Point of Sale by automatically displaying the
        generated customer invoice number directly on the POS receipt.
        This ensures better traceability and makes it easier to match POS receipts
        with their corresponding accounting invoices.

        Key Features:
        - Automatically prints invoice number on POS receipt
        - Real-time invoice number fetching after order validation
        - No changes to standard accounting workflow
        - Compatible with standard Odoo POS receipt layout
        - Clean integration without affecting POS performance
        
    """,
    "author": "CodeSphere Tech",
    "website": "https://www.codespheretech.in/",
    "category": 'Point Of Sale',
    "version": "18.0.1.0.0",
    'sequence': 0,
    "currency": "USD",
    "price": "0.00",
    "depends": ["point_of_sale", ],
    "data": [],
    "assets": {
        "point_of_sale._assets_pos": [
            "cst_pos_invoice_number/static/src/**/*",
        ],
    },
    "images": ["static/description/Banner.png"],
    "license": "LGPL-3",
    "installable": True,
    "application": False,
    "auto_install": False,
}
