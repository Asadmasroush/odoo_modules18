# NOC DMS Enterprise

Enterprise-ready Odoo module for:
- Corporate archive folders
- Documents and letters
- Multi-signature workflow
- PDF signing pages and confidentiality watermarking
- ORIGINAL base file management
- Reset signatures with reason
- Audit logs

## Tested target
- Odoo 16/17/18 (Community/Enterprise with minor UI differences)

## Optional Python dependencies for PDF stamping
Install these in the same Python environment as Odoo:

```bash
pip install reportlab pypdf
```

Without them, the module still installs, but PDF stamping after signature will raise a user-friendly error.

## Installation
1. Copy the `noc_dms_enterprise` folder into your custom addons path.
2. Restart Odoo.
3. Update Apps List.
4. Install **NOC DMS Enterprise**.

## Main groups
- DMS User
- DMS Officer
- DMS Manager

## Notes
- Signature pages are rebuilt from the ORIGINAL PDF to avoid watermark accumulation.
- Locked signed documents cannot be edited except by manager tools.
