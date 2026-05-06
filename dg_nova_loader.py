#!/usr/bin/env python3

import time
import ctypes
import argparse

import serial
import telnetlib

class Args:
    pass

def parse_args():
    parser = argparse.ArgumentParser(description="Load a DG Nova firmware image.")
    parser.add_argument(
        "-s",
        "--serial",
        type=str,
        help="Serial port port[:baud] to use for loading the firmware.",
    )
    parser.add_argument(
        "-t",
        "--telnet",
        type=str,
        help="Telnet address host[:port] to use for loading the firmware.",
    )
    parser.add_argument(
        "input_file",
        type=str,
        help="Path to the firmware image to load.",
    )
    _args = parser.parse_args()
    args = Args()
    args.input_file = _args.input_file
    args.serial = False
    args.telnet = False
    if _args.serial:
        args.serial = True
        args.port, _, baud = _args.serial.partition(":")
        args.baudrate = int(baud) if baud else 4800
    elif _args.telnet:
        args.telnet = True
        args.host, _, port = _args.telnet.partition(":")
        args.port = int(port) if port else 23
    else:
        parser.error("Either --serial or --telnet must be specified.")
        exit(1)

    return args

def main():
    args = parse_args()

    with open(args.input_file, "rb") as f:
        firmware_data = f.read()
        # 192 words maximum -1 for the length itself
        if (len(firmware_data) > 191 * 2):
            print("Firmware image is too large.")
            exit(1)

    length = len(firmware_data) // 2 + 1
    data = b"\xaa" # sync byte
    data += int(-length).to_bytes(2, "big", signed=True)
    data += firmware_data
    print("Sending %s (size: %d)" % (args.input_file, length))

    if args.serial:
        print("Using serial port %s at %d baud" % (args.port, args.baudrate))
        with serial.Serial(args.port, args.baudrate) as s:
            for b in data:
                s.write(b.to_bytes(1, "big"))
                s.flush()
                time.sleep(0.01)
    elif args.telnet:
        print("Using telnet %s:%d" % (args.host, args.port))
        with telnetlib.Telnet(args.host, args.port) as tn:
            for b in data:
                tn.write(b.to_bytes(1, "big"))
                time.sleep(0.01)

if __name__ == "__main__":
    main()
