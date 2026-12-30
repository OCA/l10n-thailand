# Copyright 2026 Ecosoft Co., Ltd (https://ecosoft.co.th/)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)

from io import BytesIO
from zipfile import ZipFile

from odoo import Command
from odoo.tests import HttpCase, tagged
from odoo.tools import mute_logger

from .common import ThAccountTaxCommon


@tagged("post_install", "-at_install")
class TestDownloadTawiReports(ThAccountTaxCommon, HttpCase):
    def test_01_download_50_tawi(self):
        """Download the 50 Tawi of one certificate, or a ZIP of several ones.
        Nothing else, and only with access to the certificates."""
        entry = self._create_tax_entry(
            self._create_wht_tax("WHT 3%"),
            [(self.partner_a, 1000.0), (self.partner_b, 1000.0)],
        )
        entry.action_post()
        certs = entry.create_wht_cert()
        certs.action_done()
        url = certs.action_download_50_tawi_bulk()["url"]
        attachments = self.env["ir.attachment"].search(
            [("res_model", "=", "withholding.tax.cert"), ("res_id", "in", certs.ids)]
        )
        self.assertEqual(len(attachments), 2)
        self.authenticate(self.env.user.login, self.env.user.login)

        # One certificate
        attachment = attachments[0]
        res = self.url_open(
            f"/l10n_th_account_tax/download_tawi_reports/{attachment.id}"
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.content, attachment.raw.content)
        self.assertIn(attachment.name, res.headers["Content-Disposition"])

        # Several certificates
        res = self.url_open(url)
        self.assertEqual(res.status_code, 200)
        self.assertIn("50_Tawi_Reports.zip", res.headers["Content-Disposition"])
        with ZipFile(BytesIO(res.content)) as zip_file:
            self.assertCountEqual(zip_file.namelist(), attachments.mapped("name"))

        # Attachment of another document
        other = self.env["ir.attachment"].create(
            {
                "name": "Other",
                "raw": b"other",
                "res_model": entry._name,
                "res_id": entry.id,
            }
        )
        self.assertEqual(self.url_open(f"{url},{other.id}").status_code, 404)

        # User of another company
        company = self.env["res.company"].create({"name": "Company 2"})
        user = self._create_new_internal_user(
            company_id=company.id, company_ids=[Command.set(company.ids)]
        )
        self.authenticate(user.login, user.login)
        with mute_logger("odoo.http"):
            res = self.url_open(url)
        self.assertEqual(res.status_code, 403)
