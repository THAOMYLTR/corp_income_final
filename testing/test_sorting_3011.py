"""[30/11] src/utils/sorting.py — xếp hồ sơ thô vào ô upload theo document matrix."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.agents.supervisor import Supervisor
from src.config import Config
from src.utils.sorting import sort_cases

LEGAL = ("GIẤY CHỨNG NHẬN ĐĂNG KÝ DOANH NGHIỆP\nCÔNG TY CỔ PHẦN\nMã số doanh nghiệp: 0101234567\n"
         "Đăng ký lần đầu: 01/01/2015\nVốn điều lệ: 10.000.000.000 đồng\nNgười đại diện theo pháp luật\n")
BCTC = ("BẢNG CÂN ĐỐI KẾ TOÁN\nTại ngày 31 tháng 12 năm 2024\nTÀI SẢN NGẮN HẠN 100\nTổng cộng tài sản 270\n"
        "Nợ ngắn hạn 310\nVốn chủ sở hữu 400\nBÁO CÁO KẾT QUẢ HOẠT ĐỘNG KINH DOANH\nDoanh thu thuần\n")


class SortCasesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.raw, self.cases, self.manifests = self.tmp / "raw", self.tmp / "cases", self.tmp / "phan_loai"
        case = self.raw / "case_1" / "lon_xon"
        case.mkdir(parents=True)
        (case / "giay_dang_ky_kinh_doanh.txt").write_text(LEGAL, encoding="utf-8")
        (case / "bao_cao_tai_chinh_2024.txt").write_text(BCTC, encoding="utf-8")
        (case / "ban_sao.txt").write_text(BCTC, encoding="utf-8")              # same content → not copied
        (case / "ghi_chu.txt").write_text("xin chào", encoding="utf-8")       # nothing matches
        self.supervisor = Supervisor(Config())                                 # keywords only, no LLM

    def rows(self):
        with (self.manifests / "case_1.csv").open(encoding="utf-8-sig") as handle:
            return {Path(r["file_goc"]).name: r for r in csv.DictReader(handle)}

    def run_sort(self, corrections=None):
        return sort_cases(self.supervisor, ["case_1"], self.raw, self.cases, self.manifests, corrections)

    def test_files_land_in_their_boxes(self):
        summary = self.run_sort()[0]
        rows = self.rows()
        self.assertEqual(rows["giay_dang_ky_kinh_doanh.txt"]["o_upload"], "ho_so_phap_ly")
        self.assertEqual(rows["bao_cao_tai_chinh_2024.txt"]["o_upload"], "ho_so_tai_chinh")
        self.assertEqual(rows["ban_sao.txt"]["o_upload"], "ho_so_tai_chinh")
        self.assertEqual(rows["ghi_chu.txt"]["o_upload"], "ho_so_khac")
        self.assertEqual(rows["ghi_chu.txt"]["can_xem_lai"], "Có")
        # ban_sao.txt comes first (sorted), so the statement with the same content is the duplicate
        self.assertIn("trùng nội dung với ban_sao.txt", rows["bao_cao_tai_chinh_2024.txt"]["ghi_chu"])
        self.assertEqual(rows["bao_cao_tai_chinh_2024.txt"]["file_dich"], "")
        self.assertTrue((self.cases / "case_1" / "ho_so_phap_ly" / "giay_dang_ky_kinh_doanh.txt").is_file())
        self.assertTrue((self.cases / "case_1" / "ho_so_tai_chinh" / "ban_sao.txt").is_file())
        self.assertTrue((self.raw / "case_1" / "lon_xon" / "ghi_chu.txt").is_file())      # originals kept
        self.assertEqual((summary["files"], summary["ho_so_tai_chinh"]), (4, 1))

    def test_correction_and_rerun_replace_last_copies(self):
        self.run_sort()
        self.run_sort({"case_1": {"ghi_chu.txt": "ho_so_vay_von"}})
        rows = self.rows()
        self.assertEqual((rows["ghi_chu.txt"]["o_upload"], rows["ghi_chu.txt"]["cach_phan_loai"]),
                         ("ho_so_vay_von", "sửa tay"))
        self.assertFalse((self.cases / "case_1" / "ho_so_khac" / "ghi_chu.txt").exists())
        self.assertTrue((self.cases / "case_1" / "ho_so_vay_von" / "ghi_chu.txt").is_file())
        self.assertFalse((self.cases / "case_1" / "ho_so_phap_ly" / "giay_dang_ky_kinh_doanh_2.txt").exists())

    def test_bad_inputs_are_reported_not_raised(self):
        self.assertIn("loi", sort_cases(self.supervisor, ["khong_co"], self.raw, self.cases, self.manifests)[0])
        same = sort_cases(self.supervisor, ["case_1"], self.raw, self.raw, self.manifests)[0]
        self.assertIn("khác nhau", same["loi"])
        wrong = self.run_sort({"case_1": {"ghi_chu.txt": "khong_phai_o"}})[0]
        self.assertIn("không phải tên ô upload", wrong["loi"])
        self.assertFalse((self.cases / "case_1").exists())          # nothing copied before the error


if __name__ == "__main__":
    unittest.main()
