# -*- coding: utf-8 -*-
{
    'name': 'HR CoE Chart',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Organizational Chart based on Coach for Center of Excellence',
    'description': """
        This module provides an organizational chart view based on the 'coach_id' field
        of employees, specifically designed for Center of Excellence (CoE) structures.
    """,
    'author': 'Brain Station 23',
    'website': 'https://brainstation-23.com',
    'license': 'LGPL-3',
    'depends': [
        'hr',
        'web_hierarchy',
    ],
    'data': [
        'views/hr_coe_employee_views.xml',
        'views/hr_coe_chart_menu.xml',
    ],
    'assets': {
        'web._assets_primary_variables': [
            'hr_coe_chart/static/src/scss/variables.scss',
        ],
        'web.assets_backend': [
            'hr_coe_chart/static/src/fields/*',
            'hr_coe_chart/static/src/views/**/*',
        ],
        'web.qunit_suite_tests': [
            'hr_coe_chart/static/tests/**/*',
        ],
    },
    'images': ['static/description/banner.gif'],
    'installable': True,
    'application': False,
    'auto_install': False,
}