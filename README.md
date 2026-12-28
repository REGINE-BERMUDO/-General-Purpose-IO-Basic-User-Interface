# STM32F407 GPIO interface with a built-in LCD

Five buttons control a 240 × 240 LCD and three LEDs on an RT-Spark (Spark-1) development board. The firmware runs in C on the STM32F407ZGT6 without an operating system.

The display has room for one status message. What should it show when several buttons are held? The application gives the LCD a fixed priority order and lets each LED follow its own button. **Hold Up and Down together** and the screen reports Up while the red and blue LEDs light together.

[Hackster walkthrough](https://www.hackster.io/547491/general-purpose-i-o-basic-user-interface-built-in-lcd-ee103a) · [Build and flash](#build-and-flash) · [Validation](#validation) · [LCD configuration](docs/lcd.md)

<img width="557" height="408" alt="RT-Spark board and external button and LED circuit" src="https://github.com/user-attachments/assets/d2055dc0-2cbd-4b8e-ab38-409a4c39fe1f" />

*The [original build photo](docs/down-button.jpg) shows the Down message on two lines and the blue LED illuminated.*

## How the interface works

```mermaid
flowchart LR
    B[Five switches] --> G[GPIOG pull-up inputs]
    G --> P[First pressed button]
    P --> F[8-bit FSMC bus]
    F --> D[Onboard LCD]
    G --> L[Up, Center, Down]
    L --> A[GPIOA active-low outputs]
    A --> E[Red, green, blue LEDs]
```

1. [main.c](Core/Src/main.c) initializes HAL, the 16 MHz internal clock, GPIO and FSMC. The firmware sets the LED outputs high before enabling output mode.
2. [drv_lcd_hw_init()](Core/Src/drv_lcd.c) initializes the RGB565 display. The application draws black `START` text on green for one second.
3. `print_switches()` checks **Up → Down → Left → Right → Center**. It writes the first matching message or spaces to clear the previous text.
4. `ToggleLEDS()` reads Up, Center and Down again. `RGBLED_Config()` sets each output from the current level. Releasing a button turns its LED off.
5. The loop waits 50 ms before repeating. Drawing and input processing add to that interval.

## Hardware and wiring

Use an RT-Spark board, a breadboard, jumper wires, five normally open pushbuttons, one red, one green and one blue LED, and three 220 Ω resistors. For the single-switch test shown in the walkthrough, start with PG1 and the blue LED. The LCD is already connected on the board.

| Button | Input | LED | Output |
| --- | --- | --- | --- |
| Up | PG0 | Red | PA2 |
| Down | PG1 | Blue | PA0 |
| Left | PG2 | — | — |
| Right | PG5 | — | — |
| Center | PG6 | Green | PA3 |

Disconnect power before changing connections. Connect each switch between its input and board ground. Internal pull-ups keep released inputs high.

**LED polarity matters.** The Hackster wiring text places the cathodes at ground. That arrangement reverses the response with this firmware because a pressed button drives the corresponding output low. To reproduce the table, wire each LED with its own resistor as follows.

```text
3.3 V ── 220 Ω ── LED anode (+) → cathode (−) ── PA2, PA3 or PA0
```

## Build and flash

The original build used STM32CubeIDE 1.19.0 on Windows. [LAB_6.ioc](LAB_6.ioc) records STM32CubeF4 1.28.3. The required HAL, CMSIS and LCD sources are included.

```sh
git clone https://github.com/REGINE-BERMUDO/-General-Purpose-IO-Basic-User-Interface.git LAB_6
cd LAB_6
```

1. In STM32CubeIDE, select **File → Import → General → Existing Projects into Workspace**. Choose the cloned folder and import **LAB_6**.
2. Select **Project → Build Project** with the Debug configuration. Build the existing sources first. Regenerating from CubeMX can affect the custom GPIO setup in `MX_GPIO_Init()`.
3. Connect board power and an STM32-compatible SWD probe. Select the [LAB_6 Debug launch configuration](LAB_6%20Debug.launch) and confirm the probe settings.
4. Start **Debug** to flash the board. Select **Resume** if execution stops at `main`. Look for the green startup screen.

### Command-line build and emulator test

On Windows, use PowerShell, Arm GNU Toolchain with newlib-nano, and Python 3 with pip. Run from the repository root with `arm-none-eabi-gcc` and `arm-none-eabi-size` on PATH. Alternatively, pass `-ToolchainBin` and the compiler's bin directory to the script.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/build.ps1
python -m venv build/venv
.\build\venv\Scripts\python.exe -m pip install -r tests/requirements.txt
.\build\venv\Scripts\python.exe tests/test_ui.py -v
```

The execution policy applies only to the build process. The script builds `build/LAB_6.elf` and a linker map using the flash linker script. Rebuild before testing after source edits. The test uses the unstripped debug ELF and runs without a connected board.

## Validation

| Check | Result and scope |
| --- | --- |
| Cross-compilation | Arm GCC 12.3.1 compiled and linked the flash image without warnings. |
| Static analysis | Cppcheck reported no warning-level findings in `Core/Src/main.c`. |
| Emulated inputs | All 32 combinations passed. [The test](tests/test_ui.py) supplies GPIOG input levels, inspects the string passed to the LCD routine and records GPIOA set/reset writes. |
| Physical evidence | The original photo documents Down and blue on the earlier build. The current image has not been flashed or bench-tested here. |

### Board checks to repeat after flashing

| Action | Expected result |
| --- | --- |
| Reset | Green background and black `START` for one second |
| Press each button separately | Matching name and only the LED listed for that button |
| Hold Left and Center | Left message and green LED |
| Hold Up and Down | Up message and red and blue LEDs |
| Release all buttons | Blank message area and all LEDs off |

For a stuck button, check the GPIOG input bit in the debugger. It should change from high to low on press. For a dark or blank screen, follow the [LCD bring-up checks](docs/lcd.md).

## Limitations and next steps

The emulator stops at the LCD call. Pixel rendering, electrical timing and switch bounce require board checks. The 50 ms delay can miss short taps and does not verify stable input over time. A transition between the two sets of reads can briefly produce different LCD and LED states.

A next revision could sample GPIOG once per cycle, debounce each input against elapsed time and redraw only when the selected message changes. Measure press-to-display latency on the board before and after that change.

## Repository guide

| Path | Purpose |
| --- | --- |
| [Core/Src](Core/Src) and [Core/Inc](Core/Inc) | Application, LCD driver, fonts, interrupt handlers and peripheral setup |
| [Core/Startup](Core/Startup) and [flash linker script](STM32F407ZGTX_FLASH.ld) | Reset vector, startup assembly and memory layout |
| [Drivers](Drivers) | STM32F4 HAL and CMSIS dependencies |
| [LAB_6.ioc](LAB_6.ioc), `.project`, `.cproject` | CubeMX settings and CubeIDE build configuration |
| [scripts](scripts), [tests](tests), [docs](docs) | Standalone build, emulator checks and hardware notes |

## Author and acknowledgments

[Regine Bermudo](https://github.com/REGINE-BERMUDO) documented the [original build on Hackster](https://www.hackster.io/547491/general-purpose-i-o-basic-user-interface-built-in-lcd-ee103a). The project demonstrates embedded C, GPIO circuit integration, parallel LCD communication, cross-compilation and testing of ARM machine code.

The LCD driver credits the RT-Thread Development Team under Apache-2.0. The font header identifies DejaVu Sans Mono. See the included [CMSIS](Drivers/CMSIS/LICENSE.txt), [STM32F4 device](Drivers/CMSIS/Device/ST/STM32F4xx/LICENSE.txt) and [HAL](Drivers/STM32F4xx_HAL_Driver/LICENSE.txt) terms. No separate project-wide license has been declared.
