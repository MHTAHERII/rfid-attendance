from machine import Pin, SPI



class MFRC522:

    DEBUG = False

    OK = 0

    NOTAGERR = 1

    ERR = 2



    # کدهای دستوری کارت

    REQIDL = 0x26

    REQALL = 0x52

    AUTHENT1A = 0x60

    AUTHENT1B = 0x61



    def __init__(self, spi, gpioRst, gpioCs):

        self.spi = spi

        self.cs = Pin(gpioCs, Pin.OUT)

        self.rst = Pin(gpioRst, Pin.OUT)

        self.cs.value(1)

        self.rst.value(0)

        self.rst.value(1)

        self.init_mfrc() # نام تابع را درست کردیم



    def _wreg(self, reg, val):

        self.cs.value(0)

        self.spi.write(bytes([(reg << 1) & 0x7E, val]))

        self.cs.value(1)



    def _rreg(self, reg):

        self.cs.value(0)

        self.spi.write(bytes([((reg << 1) & 0x7E) | 0x80]))

        val = self.spi.read(1)

        self.cs.value(1)

        return val[0]



    def _sflags(self, reg, mask):

        self._wreg(reg, self._rreg(reg) | mask)



    def _cflags(self, reg, mask):

        self._wreg(reg, self._rreg(reg) & (~mask))



    def init_mfrc(self):

        self._wreg(0x01, 0x0F) # SoftReset

        self._wreg(0x2A, 0x8D)

        self._wreg(0x2B, 0x3E)

        self._wreg(0x2D, 30)

        self._wreg(0x2C, 0)

        self._wreg(0x15, 0x40)

        self._wreg(0x11, 0x3D)

        self._sflags(0x14, 0x03) # Antenna On



    def _tocard(self, cmd, send):

        recv = []

        bits = irq_en = wait_irq = 0

        stat = self.ERR



        if cmd == 0x0E: # Authenticate

            irq_en = 0x12

            wait_irq = 0x10

        elif cmd == 0x0C: # Transceive

            irq_en = 0x77

            wait_irq = 0x30



        self._wreg(0x02, irq_en | 0x80)

        self._cflags(0x04, 0x80)

        self._sflags(0x0A, 0x80)

        self._wreg(0x01, 0x00) # Idle



        for c in send:

            self._wreg(0x09, c)

        self._wreg(0x01, cmd)



        if cmd == 0x0C:

            self._sflags(0x0D, 0x80)



        i = 2000

        while True:

            n = self._rreg(0x04)

            i -= 1

            if ~((i != 0) and ~(n & 0x01) and ~(n & wait_irq)):

                break



        self._cflags(0x0D, 0x80)



        if i != 0:

            if (self._rreg(0x06) & 0x1B) == 0x00:

                stat = self.OK

                if n & irq_en & 0x01:

                    stat = self.NOTAGERR

                elif cmd == 0x0C:

                    n = self._rreg(0x0A)

                    lbits = self._rreg(0x0C) & 0x07

                    if lbits != 0:

                        bits = (n - 1) * 8 + lbits

                    else:

                        bits = n * 8

                    if n == 0:

                        n = 1

                    if n > 16:

                        n = 16

                    for _ in range(n):

                        recv.append(self._rreg(0x09))

            else:

                stat = self.ERR

        return stat, recv, bits



    def request(self, mode):

        self._wreg(0x0D, 0x07)

        (stat, recv, bits) = self._tocard(0x0C, [mode])

        if (stat != self.OK) | (bits != 0x10):

            stat = self.ERR

        return stat, bits



    def anticoll(self):

        self._wreg(0x0D, 0x00)

        (stat, recv, bits) = self._tocard(0x0C, [0x93, 0x20])

        if stat == self.OK:

            if len(recv) == 5:

                check = 0

                for i in range(4):

                    check = check ^ recv[i]

                if check != recv[4]:

                    stat = self.ERR

            else:

                stat = self.ERR

        return stat, recv
