# Copyright 2025 Ecosoft Co., Ltd (https://ecosoft.co.th)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)

import re
from datetime import datetime

from odoo import api, models

# Invisible characters, often pasted from web pages or Word.
ZERO_WIDTH = re.compile("[\u200b\u200c\u200d\u2060\ufeff]")
# Two sara e (เเ) look like sara ae (แ).
DOUBLE_SARA_E = re.compile("\u0e40\u0e40")
# Nikhahit + sara aa (ํา) looks like sara am (ำ), also with a tone mark
# typed between them (นํ้า for น้ำ).
NIKHAHIT_SARA_AA = re.compile("\u0e4d([\u0e48-\u0e4b]?)\u0e32")
# An upper/lower vowel or tone mark typed twice draws as one.
REPEATED_MARK = re.compile("([\u0e31\u0e34-\u0e3a\u0e47-\u0e4e])\\1+")


class ThaiUtils(models.AbstractModel):
    _name = "thai.utils"
    _description = "Thai Localization Utilities"

    @api.model
    def to_thai_number(self, value):
        """Convert Arabic numerals to Thai numerals (0-9)."""
        str_value = str(value)
        thai_digits = str.maketrans("0123456789", "๐๑๒๓๔๕๖๗๘๙")
        return str_value.translate(thai_digits)

    @api.model
    def to_arabic_number(self, value):
        """Convert Thai numerals to Arabic numerals (0-9)."""
        str_value = str(value)
        arabic_digits = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")
        return str_value.translate(arabic_digits)

    @api.model
    def normalize_thai_text(self, value, collapse_spaces=True):
        """Fix Thai typing slips that look right on screen but compare unequal,
        so the same word always gets stored and searched the same way.
        With ``collapse_spaces``, also strip and squeeze whitespace."""
        if not value:
            return value
        value = ZERO_WIDTH.sub("", value)
        value = REPEATED_MARK.sub("\\1", value)
        value = DOUBLE_SARA_E.sub("\u0e41", value)
        value = NIKHAHIT_SARA_AA.sub("\\1\u0e33", value)
        if collapse_spaces:
            value = re.sub(r"\s+", " ", value).strip()
        return value

    @api.model
    def thai_month_name(self, month, short=False):
        """Convert month number (1-12) to Thai month name."""
        months = [
            None,
            "มกราคม",
            "กุมภาพันธ์",
            "มีนาคม",
            "เมษายน",
            "พฤษภาคม",
            "มิถุนายน",
            "กรกฎาคม",
            "สิงหาคม",
            "กันยายน",
            "ตุลาคม",
            "พฤศจิกายน",
            "ธันวาคม",
        ]
        months_abbr = [
            None,
            "ม.ค.",
            "ก.พ.",
            "มี.ค.",
            "เม.ย.",
            "พ.ค.",
            "มิ.ย.",
            "ก.ค.",
            "ส.ค.",
            "ก.ย.",
            "ต.ค.",
            "พ.ย.",
            "ธ.ค.",
        ]
        return months_abbr[month] if short else months[month]

    @api.model
    def format_thai_date(
        self,
        date_obj,
        month_format="full",
        buddhist_year=True,
        format_date="{day} {month} {year}",
        include_time=False,
        time_format="%H:%M",
    ):
        """
        Format a date or datetime object to Thai date string.

        Args:
            date_obj: date object
            month_format:
                "full"    → มกราคม
                "short"   → ม.ค.
                "numeric" → 01, 02, 03
            buddhist_year (bool): True = พ.ศ., False = ค.ศ.
            format_date (str): format custom
            include_time: append time part if datetime
        """
        day = date_obj.day

        # Month format
        if month_format == "numeric":
            month = f"{date_obj.month:02d}"
        elif month_format == "short":
            month = self.thai_month_name(date_obj.month, short=True)
        else:  # full
            month = self.thai_month_name(date_obj.month, short=False)

        # Year Format
        year = date_obj.year + 543 if buddhist_year else date_obj.year

        result = format_date.format(
            day=day,
            month=month,
            year=year,
        )

        # Time
        if include_time and isinstance(date_obj, datetime):
            result = f"{result} {date_obj.strftime(time_format)}"
        return result
