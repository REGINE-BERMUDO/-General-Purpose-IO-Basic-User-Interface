# RT-Spark LCD bring-up

The [original walkthrough](https://www.hackster.io/547491/general-purpose-i-o-basic-user-interface-built-in-lcd-ee103a) checks the backlight before testing display communication. These checks use the existing project and require no additional LCD wiring.

## Separate illumination from pixel transfers

1. Set a breakpoint just after `MX_GPIO_Init()` in [main.c](../Core/Src/main.c). In the debugger, set GPIOF output bit 9 high. The panel should light. This checks the backlight supply and control path only.
2. Reset and resume execution. After `MX_FSMC_Init()`, the [LCD driver](../Core/Src/drv_lcd.c) drives PD3 low for 100 ms, releases it high and waits another 100 ms.
3. Look for black `START` text on a green background. A lit panel without text warrants checking reset, chip select, data lines and the command/data signal. If execution reaches `Error_Handler()`, inspect the call stack before resetting. The handler disables interrupts and loops.

## Onboard connections

The Flexible Static Memory Controller (FSMC) maps display transactions to external memory bank 3. A18 distinguishes command and data accesses. The driver sends RGB565 pixel data over an 8-bit bus.

| Function | MCU pins in signal order |
| --- | --- |
| Backlight and reset | PF9 and PD3 |
| Bank select NE3 and command/data A18 | PG10 and PD13 |
| Read NOE and write NWE | PD4 and PD5 |
| D0 through D3 | PD14, PD15, PD0, PD1 |
| D4 through D7 | PE7, PE8, PE9, PE10 |

See the [pin configuration](../LAB_6.ioc) and [HAL pin initialization](../Core/Src/stm32f4xx_hal_msp.c). Despite its name, `LCD_PWM_BackLightInit()` uses a GPIO. Any positive value passed to `LCD_BackLightSet()` turns the backlight fully on.

## Which FSMC settings apply?

The application configures the bank twice. CubeMX initializes a shared read/write timing. Then `drv_lcd_init()` enables extended mode and configures separate timings for the same bank. Use the last two rows when inspecting the running display.

| Configuration | Address setup | Data setup | Bus turnaround | Access mode |
| --- | ---: | ---: | ---: | --- |
| Initial `MX_FSMC_Init()` | 1 | 60 | 0 | A |
| LCD read | 15 | 60 | 0 | A |
| LCD write | 9 | 8 | 0 | A |

These are HAL field values. The project uses HSI with a 16 MHz HCLK. The driver's inherited timing comments assume 168 MHz, so their nanosecond estimates do not describe this build. Verify bus timing on hardware before changing these values.

[Return to the project](../README.md)
