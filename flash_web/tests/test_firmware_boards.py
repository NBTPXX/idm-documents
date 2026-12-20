import tempfile
import unittest
from pathlib import Path

import server


class FirmwareBoardClassificationTest(unittest.TestCase):
    def test_board_directories_and_legacy_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main_dir = root / "IDM固件(Main firmware)"
            v35_dir = main_dir / "v3.5 dev"

            for platform in ("stm32", "ch32"):
                for board, prefix in (
                    ("two_pieces", "IDM"),
                    ("single_board", "IDM_AIO"),
                ):
                    board_dir = v35_dir / platform / board
                    board_dir.mkdir(parents=True)
                    (board_dir / f"{prefix}_CAN_1M_{platform}.bin").write_bytes(
                        b"firmware"
                    )

            legacy_dir = main_dir / "v3.2"
            legacy_dir.mkdir(parents=True)
            (legacy_dir / "IDM_CAN_1M_8kib_offset.bin").write_bytes(
                b"legacy"
            )

            canboot_dir = (
                root
                / "Canboot通讯频率覆写用固件(canboot deployer firmware)"
                / "ch32"
            )
            canboot_dir.mkdir(parents=True)
            (canboot_dir / "canboot_1M_deployer.bin").write_bytes(b"deployer")

            rp2040_dir = root / "rp2040"
            rp2040_dir.mkdir()
            (rp2040_dir / "IDM_rp2040_can_1M_16kib_offset.bin").write_bytes(
                b"rp2040"
            )

            firmware = server.list_firmware(str(root))

            for platform in ("stm32", "ch32"):
                v35 = next(
                    entry
                    for entry in firmware[platform]["main"]
                    if entry["label"] == "v3.5 dev"
                )
                boards = {item["name"]: item["board"] for item in v35["files"]}
                self.assertEqual(
                    sorted(boards.values()), ["single_board", "two_pieces"]
                )

            v32 = next(
                entry
                for entry in firmware["stm32"]["main"]
                if entry["label"] == "v3.2"
            )
            self.assertEqual(v32["files"][0]["board"], "two_pieces")

            deployers = firmware["ch32"]["deployer"][0]["files"]
            self.assertEqual(deployers[0]["board"], "shared")

            rp2040_main = firmware["rp2040"]["main"][0]["files"]
            self.assertEqual(rp2040_main[0]["board"], "two_pieces")


if __name__ == "__main__":
    unittest.main()
