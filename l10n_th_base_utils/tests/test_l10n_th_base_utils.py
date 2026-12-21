# Copyright 2025 Ecosoft Co., Ltd (http://ecosoft.co.th/)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)

import datetime

from odoo.tests.common import TransactionCase


class TestThaiBaseUtils(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.thai_util_model = cls.env["thai.utils"]

    def test_01_convert_thai_number(self):
        value_arabic = "459/132 ถนนสุขสวัสดิ์ แขวงราษฎร์บูรณะ เขตราษฎร์บูรณะ กรุงเทพฯ 10140"
        value_thai = "๔๕๙/๑๓๒ ถนนสุขสวัสดิ์ แขวงราษฎร์บูรณะ เขตราษฎร์บูรณะ กรุงเทพฯ ๑๐๑๔๐"

        # Convert Arabic to Thai
        self.assertEqual(self.thai_util_model.to_thai_number(value_arabic), value_thai)

        # Convert Thai to Arabic
        self.assertEqual(
            self.thai_util_model.to_arabic_number(value_thai), value_arabic
        )

    def test_02_format_thai_date(self):
        d = datetime.date(2025, 7, 2)
        result = self.thai_util_model.format_thai_date(d)
        self.assertEqual(result, "2 กรกฎาคม 2568")

        result_short = self.thai_util_model.format_thai_date(d, month_format="short")
        self.assertEqual(result_short, "2 ก.ค. 2568")

        result_numeric = self.thai_util_model.format_thai_date(
            d, month_format="numeric"
        )
        self.assertEqual(result_numeric, "2 07 2568")

        result_day_numeric = self.thai_util_model.format_thai_date(
            d, month_format="numeric", format_date="{day:02d}{month}{year}"
        )
        self.assertEqual(result_day_numeric, "02072568")

        result_year = self.thai_util_model.format_thai_date(d, format_date="{year}")
        self.assertEqual(result_year, "2568")

    def test_03_format_thai_datetime(self):
        # Datetime 2025-07-02 14:30:00
        dt = datetime.datetime(2025, 7, 2, 14, 30, 0, tzinfo=datetime.timezone.utc)

        result_date = self.thai_util_model.format_thai_date(dt)
        self.assertEqual(result_date, "2 กรกฎาคม 2568")

        result_datetime = self.thai_util_model.format_thai_date(dt, include_time=True)
        self.assertEqual(result_datetime, "2 กรกฎาคม 2568 14:30")

    def test_04_normalize_thai_text(self):
        """A user types or pastes Thai text with slips that look right on
        screen; each version comes out as the correctly typed text, which
        itself stays as it is."""
        normalize = self.thai_util_model.normalize_thai_text
        typed_right = "ค่าน้ำประปา แผนกแม่บ้าน"
        self.assertEqual(normalize(typed_right), typed_right)

        typed_wrong = [
            # Two sara e for sara ae.
            "ค่าน้ำประปา แผนก\u0e40\u0e40ม่บ้าน",
            # Nikhahit + sara aa for sara am, after the tone mark.
            "ค่าน\u0e49\u0e4d\u0e32ประปา แผนกแม่บ้าน",
            # Nikhahit + sara aa for sara am, before the tone mark.
            "ค่าน\u0e4d\u0e49\u0e32ประปา แผนกแม่บ้าน",
            # Tone mark typed twice.
            "ค\u0e48\u0e48าน้ำประปา แผนกแม่บ้าน",
            # Pasted with a zero-width space and extra spaces.
            "  ค่าน้ำ\u200bประปา \u00a0 แผนกแม่บ้าน ",
        ]
        for text in typed_wrong:
            self.assertEqual(normalize(text), typed_right, repr(text))

        # Spacing is kept when the caller asks for it.
        self.assertEqual(
            normalize(" แผนก\u0e40\u0e40ม่บ้าน  ", collapse_spaces=False),
            " แผนกแม่บ้าน  ",
        )
        # Empty values pass through.
        self.assertFalse(normalize(False))
        self.assertEqual(normalize(""), "")
