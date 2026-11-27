import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.formats.b1_format import B1File, Block as B1Block
from src.formats.b2_bit_fabric import B2File, Block as B2Block
from src.storage.b2_studio import parse_b2
from src.storage.b2_storage import DB, new_b2, add_block, UPLOAD, parse as parse_storage_b2


class RecoveredFormatTests(unittest.TestCase):
    def test_b1_original_24_bit_example_round_trip(self):
        bit_string = "100110101001101011010101"
        file = B1File([B1Block.bits(bit_string)])
        decoded = B1File.decode(file.encode())
        self.assertEqual(decoded.blocks[0].bit_count, 24)
        self.assertEqual(decoded.blocks[0].data, bytes.fromhex("9A9AD5"))
        self.assertEqual("".join(str((decoded.blocks[0].data[i // 8] >> (7 - i % 8)) & 1) for i in range(24)), bit_string)

    def test_b1_crc_round_trip_for_well_formed_final_crc_block(self):
        file = B1File([B1Block.text("Lauren recovery")])
        decoded = B1File.decode(file.encode(crc=True))
        self.assertEqual(len(decoded.blocks), 2)
        self.assertTrue(decoded.verify_crc(file.encode(crc=True)))

    def test_b2_nonempty_file_round_trip_and_content_ids(self):
        file = B2File()
        root_id = file.add(B2Block.bits("100110101001101011010101"))
        file.add(B2Block.text("B2 Bit Fabric", parent=root_id))
        decoded = B2File.decode(file.encode())
        self.assertEqual(len(decoded.blocks), 2)
        self.assertEqual(decoded.root_id, root_id)
        self.assertTrue(decoded.verify_ids())

    def test_b2_studio_parser_accepts_valid_b2_v1_file(self):
        file = B2File()
        file.add(B2Block.text("studio smoke test"))
        root_id, blocks = parse_b2(file.encode())
        self.assertEqual(root_id, file.root_id)
        self.assertEqual(len(blocks), 1)

    def test_storage_b2_database_import_and_list(self):
        raw = new_b2()
        add_block(raw, UPLOAD, b"recovery-smoke")
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "sample.b2"
            db_path = Path(td) / "storage.sqlite"
            source.write_bytes(raw)
            db = DB(db_path)
            try:
                root = db.import_b2(source)
                rows = db.list()
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0][0].hex(), root)
                self.assertEqual(rows[0][1], "sample.b2")
            finally:
                db.close()

    def test_empty_b2_reference_decoder_current_known_failure_is_documented(self):
        # Known recovered defect: the B2 spec header is 16 bytes, but this old
        # reference decoder still rejects lengths below 24 bytes. This test
        # deliberately records the current behavior; it must be changed when
        # the parser is fixed in a future version.
        empty = B2File().encode()
        self.assertEqual(len(empty), 16)
        with self.assertRaisesRegex(ValueError, "truncated B2 header"):
            B2File.decode(empty)


if __name__ == "__main__":
    unittest.main()
