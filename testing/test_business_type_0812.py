"""[08/12] Loại hình: báo cáo thực địa không ghi → theo bảng ngành TCB."""

import unittest

from src.agents.calculator import industry


class BusinessTypeFromIndustry0812Test(unittest.TestCase):
    def kind(self, name, segment="SME"):
        return industry.business_type_of(industry.lookup(name, segment))

    def test_examples(self):
        self.assertEqual(self.kind("Dịch vụ Y tế và hoạt động hỗ trợ y tế"), "dich_vu_khac")
        self.assertEqual(self.kind("Thương mại Dược, vật tư thiết bị Y tế"), "thuong_mai")
        self.assertEqual(self.kind("Sản xuất Dược phẩm, vật tư và thiết bị y tế"), "san_xuat")
        self.assertEqual(self.kind("Xây dựng dân dụng"), "dich_vu_xay_lap")
        self.assertEqual(self.kind("Xây dựng các công trình điện"), "dich_vu_xay_lap")
        self.assertEqual(self.kind("Chủ đầu tư Khu công nghiệp"), "")       # not stated → ask the user
        self.assertEqual(industry.business_type_of(None), "")

    def test_every_row_is_known_or_left_blank(self):
        allowed = {"", "san_xuat", "thuong_mai", "dich_vu_xay_lap", "dich_vu_khac"}
        kinds = {industry.business_type_of(row) for row in industry.industries()}
        self.assertTrue(kinds <= allowed)
        self.assertEqual(set(industry.BUSINESS_TYPE_LABELS), allowed - {""})


if __name__ == "__main__":
    unittest.main()
