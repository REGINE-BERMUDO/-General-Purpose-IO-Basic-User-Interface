# General Purpose I/O — Basic User Interface on RT-Spark

Press one of five buttons to display its name on the RT-Spark (Spark-1) board’s built-in 240 × 240 LCD. Up, Center, and Down also control three external LEDs. The STM32F407ZGT6 reads the switches through GPIO and writes to the display over an 8-bit FSMC bus.

[Project walkthrough and photos on Hackster](https://www.hackster.io/547491/general-purpose-i-o-basic-user-interface-built-in-lcd-ee103a)

<img width="557" height="408" alt="image" src="https://github.com/user-attachments/assets/d2055dc0-2cbd-4b8e-ab38-409a4c39fe1f" />


*Down button test from the Hackster build. The message wraps onto two lines and the blue LED lights.*

## Wiring

Use red, green, and blue LEDs, three 220 Ω resistors, a breadboard, and jumper wires. The Hackster parts list includes one tactile switch. For a single-button test, connect it to PG1 and ground to reproduce the photo. To test all five inputs together, use five normally open buttons. Disconnect power before changing connections.

| Button | Input | LED | Output |
| --- | --- | --- | --- |
| Up | PG0 | Red | PA2 |
| Down | PG1 | Blue | PA0 |
| Left | PG2 | — | — |
| Right | PG5 | — | — |
| Center | PG6 | Green | PA3 |

Connect each button between its input and board ground. Internal pull-ups hold the inputs high until a press pulls them low.

**Check LED polarity before powering up.** The [firmware](Core/Src/main.c) drives each output low to turn the LED on. Wire each LED as shown below, with a separate resistor per LED.

```text
3.3 V ── 220 Ω ── LED anode (+) → cathode (−) ── PAx
```

The Hackster walkthrough describes grounded cathodes. With that wiring, the LEDs respond in reverse. The table assumes the active-low wiring above.

## Build and flash

The Hackster build used STM32CubeIDE 1.19.0 on Windows.

1. In STM32CubeIDE, choose **File → Import → General → Existing Projects into Workspace**. Select the folder containing `.project` and import **LAB_6**.
2. Connect the board to power and an STM32-compatible debug probe. Select **Project → Build Project**.
3. Start **Debug** with the included [launch configuration](LAB_6%20Debug.launch). If execution pauses at `main`, select **Resume**.

Build the checked-in sources directly. The LED and button configuration lives in the user sections of `MX_GPIO_Init()`. If you regenerate from [LAB_6.ioc](LAB_6.ioc), review those sections before flashing.

## Test the built-in LCD

The onboard display needs no breadboard connections. The project includes the [LCD driver](Core/Src/drv_lcd.c), [header](Core/Inc/drv_lcd.h), and [fonts](Core/Inc/drv_lcd_font.h). The application runs without an RTOS.

1. **Check the backlight.** PF9 (`LCD_BL`) is a GPIO output. To test it independently, pause just after `MX_GPIO_Init()` and set GPIOF output bit 9 high in the debugger. The panel should light up. This checks the backlight alone.
2. **Check display communication.** Reset and run the firmware. After `MX_FSMC_Init()`, `drv_lcd_hw_init()` pulses PD3 (`LCD_RST`) low and then high. A green screen with black `START` text confirms that the display accepts commands and pixel data.

If the panel lights but stays blank, compare [LAB_6.ioc](LAB_6.ioc) and [MX_FSMC_Init()](Core/Src/main.c) with these settings.

| FSMC setting | Project value |
| --- | --- |
| Chip select | Bank 3, NE3 on PG10 |
| Command/data select | A18 on PD13 |
| Data bus and access mode | 8-bit, mode A |
| Address setup / data setup / bus turnaround | 1 / 60 / 0 |

## Verify the controls

| Action | Expected result |
| --- | --- |
| Reset | Black `START` text appears on green for one second. |
| Press each button separately | The LCD names the button. Only the LED listed for that button lights. |
| Hold Up and Down together | The LCD reports Up. Red and blue both light. |
| Release all buttons | The message clears and all LEDs turn off. |

The LCD shows the first pressed button in this order — **Up → Down → Left → Right → Center**. The LEDs follow their inputs independently. The loop waits 50 ms after each update, so very short taps can be missed.

If a button appears stuck, inspect its GPIOG input bit in the debugger. It should read high when released and low when pressed.
