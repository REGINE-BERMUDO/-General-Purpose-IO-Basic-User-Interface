# General Purpose I/O — Basic User Interface on RT-Spark

Press one of five buttons to display its name on the RT-Spark (Spark-1) board’s built-in 240 × 240 LCD. Up, Center, and Down also control three external LEDs. The STM32F407ZGT6 reads the switches through GPIO and writes to the display over an 8-bit FSMC bus.

[Project walkthrough and photos on Hackster](https://www.hackster.io/547491/general-purpose-i-o-basic-user-interface-built-in-lcd-ee103a)

![RT-Spark LCD showing “Button Down is Pressed” beside the illuminated blue LED](docs/down-button.jpg)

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

The onboard LCD uses PF9 for the backlight, PD3 for reset, and FSMC bank 3 for data. It needs no breadboard connections.

## Build and flash

The Hackster build used STM32CubeIDE 1.19.0 on Windows.

1. In STM32CubeIDE, choose **File → Import → General → Existing Projects into Workspace**. Select the folder containing `.project` and import **LAB_6**.
2. Connect the board to power and an STM32-compatible debug probe. Select **Project → Build Project**.
3. Start **Debug** with the included [launch configuration](LAB_6%20Debug.launch). If execution pauses at `main`, select **Resume**.

Build the checked-in sources directly. The LED and button configuration lives in the user sections of `MX_GPIO_Init()`. If you regenerate from [LAB_6.ioc](LAB_6.ioc), review those sections before flashing.

## Verify on the board

| Action | Expected result |
| --- | --- |
| Reset | Black `START` text appears on green for one second. |
| Press each button separately | The LCD names the button. Only the LED listed for that button lights. |
| Hold Up and Down together | The LCD reports Up. Red and blue both light. |
| Release all buttons | The message clears and all LEDs turn off. |

The LCD shows the first pressed button in this order — **Up → Down → Left → Right → Center**. The LEDs follow their inputs independently. The loop waits 50 ms after each update, so very short taps can be missed.

If the backlight stays dark, check PF9 first. If the screen lights but stays blank, check PD3 and the FSMC setup in [main.c](Core/Src/main.c), then inspect [the LCD driver](Core/Src/drv_lcd.c).
