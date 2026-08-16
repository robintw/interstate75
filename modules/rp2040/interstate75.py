from pimoroni import RGBLED, Button
from picographics import PicoGraphics, PEN_RGB888, DISPLAY_INTERSTATE75_32X32, DISPLAY_INTERSTATE75_64X32, DISPLAY_INTERSTATE75_96X32, DISPLAY_INTERSTATE75_96X48, DISPLAY_INTERSTATE75_128X32, DISPLAY_INTERSTATE75_64X64, DISPLAY_INTERSTATE75_128X64, DISPLAY_INTERSTATE75_192X64, DISPLAY_INTERSTATE75_256X64, DISPLAY_INTERSTATE75_128X128, DISPLAY_INTERSTATE75_60X40, DISPLAY_INTERSTATE75_80X40
from pimoroni_i2c import PimoroniI2C
import hub75
import sys

# Index Constants
SWITCH_A = 0
SWITCH_B = 1
SWITCH_BOOT = 1


class Interstate75:
    I2C_SDA_PIN = 20
    I2C_SCL_PIN = 21
    SWITCH_PINS = (14, 23)
    SWITCH_PINS_W = (14, 15)
    LED_R_PIN = 16
    LED_G_PIN = 17
    LED_B_PIN = 18

    # Display Types
    DISPLAY_INTERSTATE75_32X32 = DISPLAY_INTERSTATE75_32X32
    DISPLAY_INTERSTATE75_64X32 = DISPLAY_INTERSTATE75_64X32
    DISPLAY_INTERSTATE75_96X32 = DISPLAY_INTERSTATE75_96X32
    DISPLAY_INTERSTATE75_96X48 = DISPLAY_INTERSTATE75_96X48
    DISPLAY_INTERSTATE75_128X32 = DISPLAY_INTERSTATE75_128X32
    DISPLAY_INTERSTATE75_64X64 = DISPLAY_INTERSTATE75_64X64
    DISPLAY_INTERSTATE75_128X64 = DISPLAY_INTERSTATE75_128X64
    DISPLAY_INTERSTATE75_192X64 = DISPLAY_INTERSTATE75_192X64
    DISPLAY_INTERSTATE75_256X64 = DISPLAY_INTERSTATE75_256X64
    DISPLAY_INTERSTATE75_128X128 = DISPLAY_INTERSTATE75_128X128
    DISPLAY_INTERSTATE75_60X40 = DISPLAY_INTERSTATE75_60X40
    DISPLAY_INTERSTATE75_80X40 = DISPLAY_INTERSTATE75_80X40

    PANEL_GENERIC = hub75.PANEL_GENERIC
    PANEL_FM6126A = hub75.PANEL_FM6126A

    # Scan patterns for panels that aren't wired for a plain 1:(height/2)
    # scan. Numbered to match --led-multiplexing in rpi-rgb-led-matrix.
    MULTIPLEX_DIRECT = hub75.MULTIPLEX_DIRECT
    MULTIPLEX_STRIPE = hub75.MULTIPLEX_STRIPE
    MULTIPLEX_CHECKERED = hub75.MULTIPLEX_CHECKERED
    MULTIPLEX_SPIRAL = hub75.MULTIPLEX_SPIRAL
    MULTIPLEX_ZSTRIPE = hub75.MULTIPLEX_ZSTRIPE
    MULTIPLEX_ZNMIRRORZSTRIPE = hub75.MULTIPLEX_ZNMIRRORZSTRIPE
    MULTIPLEX_COREMAN = hub75.MULTIPLEX_COREMAN
    MULTIPLEX_KALER2SCAN = hub75.MULTIPLEX_KALER2SCAN
    MULTIPLEX_ZSTRIPEUNEVEN = hub75.MULTIPLEX_ZSTRIPEUNEVEN
    MULTIPLEX_P10_128X4_Z = hub75.MULTIPLEX_P10_128X4_Z
    MULTIPLEX_QIANGLIQ8 = hub75.MULTIPLEX_QIANGLIQ8
    MULTIPLEX_INVERSEDZSTRIPE = hub75.MULTIPLEX_INVERSEDZSTRIPE
    MULTIPLEX_P10OUTDOOR1R1G1_1 = hub75.MULTIPLEX_P10OUTDOOR1R1G1_1
    MULTIPLEX_P10OUTDOOR1R1G1_2 = hub75.MULTIPLEX_P10OUTDOOR1R1G1_2
    MULTIPLEX_P10OUTDOOR1R1G1_3 = hub75.MULTIPLEX_P10OUTDOOR1R1G1_3
    MULTIPLEX_P10COREMAN = hub75.MULTIPLEX_P10COREMAN
    MULTIPLEX_P8OUTDOOR1R1G1 = hub75.MULTIPLEX_P8OUTDOOR1R1G1
    MULTIPLEX_FLIPPEDSTRIPE = hub75.MULTIPLEX_FLIPPEDSTRIPE
    MULTIPLEX_P10OUTDOOR32X16HALFSCAN = hub75.MULTIPLEX_P10OUTDOOR32X16HALFSCAN
    MULTIPLEX_P10OUTDOOR32X16QUARTERSCAN = hub75.MULTIPLEX_P10OUTDOOR32X16QUARTERSCAN
    MULTIPLEX_P3OUTDOOR64X64 = hub75.MULTIPLEX_P3OUTDOOR64X64
    MULTIPLEX_DOUBLEZ = hub75.MULTIPLEX_DOUBLEZ
    MULTIPLEX_P4OUTDOOR80X40 = hub75.MULTIPLEX_P4OUTDOOR80X40
    # Local addition, no rpi-rgb-led-matrix equivalent: two rows
    # interleaved in 16 pixel blocks, for panels wired for more
    # columns than are populated.
    MULTIPLEX_BLOCK16PAIR = hub75.MULTIPLEX_BLOCK16PAIR

    COLOR_ORDER_RGB = hub75.COLOR_ORDER_RGB
    COLOR_ORDER_RBG = hub75.COLOR_ORDER_RBG
    COLOR_ORDER_GRB = hub75.COLOR_ORDER_GRB
    COLOR_ORDER_GBR = hub75.COLOR_ORDER_GBR
    COLOR_ORDER_BRG = hub75.COLOR_ORDER_BRG
    COLOR_ORDER_BGR = hub75.COLOR_ORDER_BGR

    # Count Constants
    NUM_SWITCHES = 2

    def __init__(self, display, panel_type=hub75.PANEL_GENERIC, stb_invert=False, color_order=hub75.COLOR_ORDER_RGB, pen_type=PEN_RGB888,
                 multiplex=hub75.MULTIPLEX_DIRECT, panel_width=0, panel_height=0):
        self.interstate75w = "Pico W" in sys.implementation._machine  # noqa: SLF001
        self.display = PicoGraphics(display=display, pen_type=pen_type)
        self.width, self.height = self.display.get_bounds()

        out_width = self.width
        out_height = self.height

        if display == DISPLAY_INTERSTATE75_128X128:
            out_width = 256
            out_height = 64

        # panel_width/panel_height describe one physical panel, so a chain of
        # them can be split up before the scan pattern is applied. They only
        # matter when multiplex is set; 0 means the display is one panel.
        self.hub75 = hub75.Hub75(out_width, out_height, panel_type=panel_type, stb_invert=stb_invert, color_order=color_order,
                                 multiplex=multiplex, panel_width=panel_width, panel_height=panel_height)
        self.hub75.start()
        if self.interstate75w:
            self._switch_pins = self.SWITCH_PINS_W
        else:
            self._switch_pins = self.SWITCH_PINS

        # Set up the user switches
        self.__switches = []
        for i in range(self.NUM_SWITCHES):
            self.__switches.append(Button(self._switch_pins[i]))

        self.__rgb = RGBLED(Interstate75.LED_R_PIN, Interstate75.LED_G_PIN, Interstate75.LED_B_PIN, invert=True)

        # Set up the i2c for Qw/st and Breakout Garden
        self.i2c = PimoroniI2C(self.I2C_SDA_PIN, self.I2C_SCL_PIN, 100000)

    def update(self, buffer=None):
        if buffer is None:
            buffer = self.display
        self.hub75.update(buffer)

    def switch_pressed(self, switch):
        if switch < 0 or switch >= self.NUM_SWITCHES:
            raise ValueError("switch out of range. Expected SWITCH_A (0), SWITCH_B/BOOT (1)")
        return self.__switches[switch].is_pressed

    def set_led(self, r, g, b):
        self.__rgb.set_rgb(r, g, b)
