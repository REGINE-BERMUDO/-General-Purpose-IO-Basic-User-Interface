"""Run the UI routines from the debug ELF with synthetic STM32 GPIO registers."""
import struct
import unittest
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_MEM_WRITE, UC_MODE_MCLASS, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R3, UC_ARM_REG_SP

IMAGE = Path(__file__).resolve().parents[1] / "build" / "LAB_6.elf"
FLASH, RAM = 0x08000000, 0x20000000
GPIOA_BSRR, GPIOG_IDR = 0x40020018, 0x40021810
BUTTONS = [(0, "Up"), (1, "Down"), (2, "Left"), (5, "Right"), (6, "Center")]


class ButtonTest(unittest.TestCase):
    def setUp(self):
        self.cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        self.cpu.mem_map(FLASH, 0x100000)
        self.cpu.mem_map(RAM, 0x20000)
        self.cpu.mem_map(0x40020000, 0x2000)
        with IMAGE.open("rb") as stream:
            elf = ELFFile(stream)
            for segment in elf.iter_segments():
                if segment["p_type"] == "PT_LOAD" and segment["p_filesz"]:
                    self.cpu.mem_write(segment["p_vaddr"], segment.data())
            self.symbols = {s.name: s["st_value"] for s in
                            elf.get_section_by_name(".symtab").iter_symbols()}
        self.cpu.hook_add(UC_HOOK_MEM_WRITE, self.record_led_write,
                          begin=GPIOA_BSRR, end=GPIOA_BSRR)

    def record_led_write(self, cpu, access, address, size, value, context):
        # BSRR sets pins in the low half and resets them in the high half.
        self.writes.append(value)

    def run_until(self, function, stop):
        self.cpu.reg_write(UC_ARM_REG_SP, RAM + 0x20000)
        self.cpu.reg_write(UC_ARM_REG_LR, (FLASH + 0xFFFF0) | 1)
        self.cpu.emu_start(self.symbols[function] | 1, stop, count=2000)
        self.assertEqual(self.cpu.reg_read(UC_ARM_REG_PC), stop)

    def test_all_button_states(self):
        for mask in range(32):
            pressed = [item for bit, item in enumerate(BUTTONS) if mask & (1 << bit)]
            with self.subTest(pressed=pressed):
                inputs = 0xFFFF ^ sum(1 << pin for pin, _ in pressed)
                self.cpu.mem_write(GPIOG_IDR, struct.pack("<I", inputs))

                # Stop at the LCD call. The fourth argument is the message pointer.
                self.run_until("print_switches", self.symbols["lcd_show_string"] & ~1)
                address = self.cpu.reg_read(UC_ARM_REG_R3)
                message = bytes(self.cpu.mem_read(address, 64)).split(b"\0")[0]
                expected = f"Button {pressed[0][1]} is Pressed" if pressed else ""
                self.assertEqual(" ".join(message.decode().split()), expected)
                self.assertGreaterEqual(len(message), 24)

                self.writes = []
                self.run_until("ToggleLEDS", FLASH + 0xFFFF0)
                expected_writes = []
                for button, led in [(0, 2), (6, 3), (1, 0)]:
                    high = inputs & (1 << button)
                    expected_writes.append(1 << (led if high else led + 16))
                self.assertCountEqual(self.writes, expected_writes)


if __name__ == "__main__":
    unittest.main()
