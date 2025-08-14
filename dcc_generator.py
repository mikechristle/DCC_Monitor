# ----------------------------------------------------------------------
# DCC Test Signal Generator
# MIT Licence 2025 Mike Christle
# ----------------------------------------------------------------------

from machine import Pin
from array import array
from time import sleep

import rp2


class DCC_Generator:

    # ----------------------------------------------------------------------
    def __init__(self, sm, gpio, sync):
        """
        sm      State Machine number.
        gpio    GPIO number of output pin.
        sync    GPIO number of sync pulse pin.
                Sync pulse is output at start of each DCC message.
        """

        # Frequency can be varied to test Cature modules tolerance
        # for signal timing variations.
        freq = int(500_000 * 1.00)

        self.pin = Pin(gpio, mode=Pin.OUT)
        self.sync = Pin(sync, mode=Pin.OUT)
        self.sm = rp2.StateMachine(sm,
                                   self.dcc_gen,
                                   freq=freq,
                                   set_base=self.pin
                                   )


    # ----------------------------------------------------------------------
    def start(self):
        """Start message generation."""

        self.sm.active(1)
        print('DCC Generator State Machines Started')


    # ----------------------------------------------------------------------
    def stop(self):
        """Stop message generation."""

        self.sm.active(0)
        print('DCC Generator State Machines Stopped')


    # ----------------------------------------------------------------------
    def active(self):
        """Returns True if messages are being generated."""

        return self.sm.active()


    # ----------------------------------------------------------------------
    def send_message(self, msg):
        """
        Send a message.
        msg    Any iterable object with message data.
        """

        # Create a half word array.
        count = len(msg)
        bfr = array('H', [0 for _ in range(count + 3)])

        # Add the preamble
        bfr[0] = 0x0780
        bfr[1] = 0xFF00

        # Add message data and calculate checksum
        checksum = 0
        for i in range(count):
            val = msg[i]
            bfr[i + 2] = val << 8
            checksum ^= val

        # Add the checksum with end of message flag
        bfr[i + 3] = (checksum << 8) | 0x80

        # Output a sync pulse to trigger an oscilloscope
        self.sync.high()
        self.sync.low()

        # Send the message to the TX fifo
        self.sm.put(bfr, 16)
        while self.sm.tx_fifo() > 0:
            pass


    # ----------------------------------------------------------------------
    # PIO Program
    # ----------------------------------------------------------------------
    @rp2.asm_pio(set_init=rp2.PIO.OUT_HIGH, fifo_join=rp2.PIO.JOIN_TX) 
    def dcc_gen():

        label('lbl0')
        set(x, 0)
        set(y, 8)

        # Pull a word from the fifo
        # If fifo is empty, use the zero from x register
        pull(noblock)

        # Move MSB to the x register
        label('lbl1')
        out(x, 1)

        # Drive the DCC signal low
        set(pins, 0)

        # Test the bit in the x register
        jmp(not_x, 'lbl2')

        # Delay for a zero bit, then drive signal high
        nop() [26]
        set(pins, 1) [26]

        # Test and decrement bit counter
        jmp(y_dec, 'lbl1')
        jmp('lbl0')

        # Delay for a one bit, then drive signal high
        label('lbl2')
        nop() [20]
        nop() [26]
        set(pins, 1) [20]
        nop() [26]

        # Test and decrement bit counter
        jmp(y_dec, 'lbl1')
        jmp('lbl0')


# ----------------------------------------------------------------------
if __name__ == "__main__":

    gen = DCC_Generator(0, 16, 0)
    gen.start()
    sleep(1)
    gen.send_message((0x55,))
    gen.send_message((1, 2, 4, 8, 16, 32, 64, 128, 0x55, 0xAA))
    sleep(1)
    gen.stop()
    print('Done')
