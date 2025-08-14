# ----------------------------------------------------------------------
# DCC Test Main
# MIT Licence 2025 Mike Christle
# ----------------------------------------------------------------------

from time import sleep, ticks_ms
from random import randint
from dcc_generator import DCC_Generator
from dcc_capture import DCC_Capture


error_count = 0


# ----------------------------------------------------------------------
def send_test_patterns(count):
    """
    Send test messages with constantly incrementing values.
    count    NUmber of messages to send.
    """

    val = 0

    for _ in range(count):
        cnt = randint(1, 16)
        if cnt == 16:
            cnt = randint(16, 200)
        bfr = [val + x for x in range(cnt)]
        val += cnt
        gen.send_message(bfr)


# ----------------------------------------------------------------------
def callback(data):
    """
    Called by the DCC_Capture class when a message is recieved.
    data    A tuple with the timestamp and a bytearray of data.
    """

    global error_count

    # Print the timestamp in seconds with accurace of milliseconds.
    print(f'{data[0] / 1000.0:>8.3f}', end='')

    # Print message data and calculate checksum
    cs = 0
    for val in data[1]:
        print(f' {val:02X}', end='')
        cs ^= val

    # Check validity of checksum
    if cs == 0:
        print('  OK')
    else:
        print('  ERROR')
        error_count += 1


# ----------------------------------------------------------------------
gen = DCC_Generator(4, 16, 0)
gen.start()

cap = DCC_Capture(0, 17, callback)
cap.start()

MENU = (
    "\nDCC Capture Loopback Test\n"
    "0 - Send zero message\n"
    "1 - Send all ones message\n"
    "2 - Send 55 AA message\n"
    "3 - Send 2000 random sized messages\n"
    )


while True:
    cmd = input('> ')
    if len(cmd) == 0:
        print(MENU)

    elif cmd == 'x':
        break

    elif cmd[0] == '0':
        gen.send_message((0,))
        sleep(0.3)

    elif cmd[0] == '1':
        gen.send_message((255,))
        sleep(0.3)

    elif cmd[0] == '2':
        gen.send_message((0x55, 0xAA))
        sleep(0.3)

    elif cmd[0] == '3':
        error_count = 0
        send_test_patterns(2000)
        sleep(1)
        print('Error Count', error_count)


gen.stop()
cap.stop()
