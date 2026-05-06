#!/usr/bin/env python3

import os
import ctypes
import argparse

class NoAccumulatorInstructon(ctypes.BigEndianStructure):
    _pack_ = 1
    _fields_ = [
        ("type", ctypes.c_uint16, 3),
        ("opcode", ctypes.c_uint16, 2),
        ("indirect", ctypes.c_uint16, 1),
        ("index", ctypes.c_uint16, 2),
        ("displacement", ctypes.c_uint16, 8),
    ]

    def __init__(self, opcode, indirect, index, displacement):
        self.type = 0b000
        self.opcode = opcode
        self.indirect = indirect
        self.index = index
        self.displacement = displacement

class OneAccumulatorInstruction(ctypes.BigEndianStructure):
    _pack_ = 1
    _fields_ = [
        ("type", ctypes.c_uint16, 1),
        ("opcode", ctypes.c_uint16, 2),
        ("ac", ctypes.c_uint16, 2),
        ("indirect", ctypes.c_uint16, 1),
        ("index", ctypes.c_uint16, 2),
        ("displacement", ctypes.c_uint16, 8),
    ]

    def __init__(self, opcode, ac, indirect, index, displacement):
        self.type = 0b0
        self.opcode = opcode
        self.ac = ac
        self.indirect = indirect
        self.index = index
        self.displacement = displacement

class TwoAccumulatorInstruction(ctypes.BigEndianStructure):
    _pack_ = 1
    _fields_ = [
        ("type", ctypes.c_uint16, 1),
        ("acs", ctypes.c_uint16, 2),
        ("acd", ctypes.c_uint16, 2),
        ("opcode", ctypes.c_uint16, 3),
        ("sh", ctypes.c_uint16, 2),
        ("c", ctypes.c_uint16, 2),
        ("noload", ctypes.c_uint16, 1),
        ("skip", ctypes.c_uint16, 3),
    ]

    def __init__(self, acs, acd, opcode, sh, c, noload, skip):
        self.type = 0b1
        self.acs = acs
        self.acd = acd
        self.opcode = opcode
        self.sh = sh
        self.c = c
        self.noload = noload
        self.skip = skip

class IOInstruction(ctypes.BigEndianStructure):
    _pack_ = 1
    _fields_ = [
        ("type", ctypes.c_uint16, 3),
        ("ac", ctypes.c_uint16, 2),
        ("opcode", ctypes.c_uint16, 3),
        ("control", ctypes.c_uint16, 2),
        ("device", ctypes.c_uint16, 6),
    ]

    def __init__(self, ac, opcode, control, device):
        self.type = 0b011
        self.ac = ac
        self.opcode = opcode
        self.control = control
        self.device = device

class RawData(ctypes.BigEndianStructure):
    _pack_ = 1
    _fields_ = [
        ("data", ctypes.c_uint16, 16),
    ]

    def __init__(self, data):
        self.data = data

class LDAInstruction(OneAccumulatorInstruction):
    def __init__(self, ac, indirect, index, displacement):
        super().__init__(0b01, ac, indirect, index, displacement)

class STAInstruction(OneAccumulatorInstruction):
    def __init__(self, ac, indirect, index, displacement):
        super().__init__(0b10, ac, indirect, index, displacement)

class ADDInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b110, sh, c, noload, skip)

class SUBInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b101, sh, c, noload, skip)

class NEGInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b001, sh, c, noload, skip)

class ADCInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b100, sh, c, noload, skip)

class MOVInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b010, sh, c, noload, skip)

class INCInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b011, sh, c, noload, skip)

class COMInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b000, sh, c, noload, skip)

class ANDInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, sh, c, noload, skip):
        super().__init__(acs, acd, 0b111, sh, c, noload, skip)

class PSHAInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b011, 0b00, 0b000001)

class POPAInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b011, 0b10, 0b000001)

class SAVInstruction(IOInstruction):
    def __init__(self):
        super().__init__(0b101, 0b00, 0b000001)

class MTSPInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b010, 0b00, 0b000001)

class MTFPInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b000, 0b00, 0b000001)

class MFSPInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b010, 0b10, 0b000001)

class MFFPInstruction(IOInstruction):
    def __init__(self, ac):
        super().__init__(ac, 0b000, 0b10, 0b1000001)

class JMPInstruction(NoAccumulatorInstructon):
    def __init__(self, indirect, index, displacement):
        super().__init__(0b00, indirect, index, displacement)

class JSRInstruction(NoAccumulatorInstructon):
    def __init__(self, indirect, index, displacement):
        super().__init__(0b01, indirect, index, displacement)

class ISZInstruction(NoAccumulatorInstructon):
    def __init__(self, indirect, index, displacement):
        super().__init__(0b10, indirect, index, displacement)

class DSZInstruction(NoAccumulatorInstructon):
    def __init__(self, indirect, index, displacement):
        super().__init__(0b11, indirect, index, displacement)

class RETInstruction(IOInstruction):
    def __init__(self):
        super().__init__(0b00, 0b111, 0b00, 0b000001)

class TRAPInstruction(TwoAccumulatorInstruction):
    def __init__(self, acs, acd, trap):
        super().__init__(acs, acd, (trap >> 0) & 7, (trap >> 3) & 3, (trap >> 5) & 3, 0b1, 0b000)
        self.type = 0b0

class DIAInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b001, control, device)

class DIBInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b011, control, device)

class DICInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b101, control, device)

class DOAInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b010, control, device)

class DOBInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b100, control, device)

class DOCInstruction(IOInstruction):
    def __init__(self, ac, control, device):
        super().__init__(ac, 0b110, control, device)

class SKPInstruction(IOInstruction):
    def __init__(self, control, device):
        super().__init__(0b00, 0b111, control, device)

class NIOInstruction(IOInstruction):
    def __init__(self, control, device):
        super().__init__(0b00, 0b000, control, device)

class Label:
    LOC_UNKNOWN = -1

    def __init__(self, name, loc=LOC_UNKNOWN):
        self.name = name
        self.loc = loc
        self.previous = []

def parse_args():
    parser = argparse.ArgumentParser(description="DataGeneral Nova assembler")
    parser.add_argument(
        "input_file",
        type=str,
        help="Input file to assemble"
    )
    parser.add_argument(
        "-o",
        "--output_file",
        type=str,
        default="a.out",
        help="Output file to write the assembled binary to"
    )
    parser.add_argument(
        "-s",
        "--start",
        type=int,
        default=-1,
        help="Offset to start writing the assembled binary to"
    )
    parser.add_argument(
        "-r",
        "--radix",
        type=int,
        default=8,
        choices=[2, 8, 10, 16],
        help="Initial radix for interpreting numbers in the input file"
    )
    return parser.parse_args()

def apply_macros(macros, line):
    for macro in macros:
        line = line.replace(macro, macros[macro])
    return line

def postfix_none(postfix):
    return {}

def postfix_carry_shift_load(postfix):
    if "Z" in postfix:
        carry = 0b01
    elif "O" in postfix:
        carry = 0b10
    elif "C" in postfix:
        carry = 0b11
    else:
        carry = 0b00

    if "L" in postfix:
        shift = 0b01
    elif "R" in postfix:
        shift = 0b10
    elif "S" in postfix:
        shift = 0b11
    else:
        shift = 0b00

    noload = 0b1 if "#" in postfix else 0b0

    return {
        "c": carry,
        "sh": shift,
        "noload": noload,
    }

def postfix_device_control(postfix):
    if "S" in postfix:
        control = 0b01
    elif "C" in postfix:
        control = 0b10
    elif "P" in postfix:
        control = 0b11
    else:
        control = 0b00

    return {
        "control": control,
    }

def postfix_device_test(postfix):
    if "BN" in postfix:
        control = 0b00
    elif "BZ" in postfix:
        control = 0b01
    elif "DN" in postfix:
        control = 0b10
    elif "DZ" in postfix:
        control = 0b11

    return {
        "control": control,
    }

def args_none(args, radix):
    return {}

def args_accumlator(args, radix):
    if not args.isdigit():
        raise ValueError("Invalid accumulator value '%s'" % args)

    ac = int(args, radix)
    if ac < 0 or ac > 3:
        raise ValueError("Unknown accumulator value %d" % ac)

    return {
        "ac": ac,
    }

def args_displacement(args, radix):
    if "@" in args:
        args = args.replace("@", "")
        indirect = 1
    else:
        indirect = 0

    if "," in args:
        args, index = args.split(",")
        index = int(index, radix)
        if index < 0 or index > 3:
            raise ValueError("Unknown index value %d" % index)
    elif "." in args:
        args = args.replace(".", "")
        index = 0b01
    else:
        index = 0b00

    try:
        displacement = int(args, radix)
        if index == 0 and (displacement < 0 or displacement > 255):
            raise ValueError("Invalid displacement value %d" % displacement)
        elif (displacement < -128 or displacement > 127):
            raise ValueError("Invalid displacement value %d" % displacement)
    except ValueError:
        if not args[0].isalpha() and not args[0] == ".":
            raise ValueError("Invalid displacement value %s" % args)

        # See if its a known label
        global labels
        global loc
        index = 0b01
        if args in labels and labels[args].loc != Label.LOC_UNKNOWN:
            displacement = labels[args].loc - loc
            if (displacement < -128 or displacement > 127):
                raise ValueError("Unreachable label %s at location %06o from %06o" % (args, labels[args].loc, loc))
        else:
            # Unknown label, needs special handling
            displacement = args

    return {
        "indirect": indirect,
        "index": index,
        "displacement": displacement,
    }

def args_accumlator_displacement(args, radix):
    ac_args, displacement_args = args.split(",", 1)

    ac = args_accumlator(ac_args, radix)
    displacement = args_displacement(displacement_args, radix)
    ac.update(displacement)
    return ac

def args_acs_acd_skip(args, radix):
    parts = args.split(",")

    if len(parts) == 3:
        acs_args, acd_args, skip_args = parts
    elif len(parts) == 2:
        acs_args, acd_args = parts
        skip_args = None
    else:
        raise ValueError("Invalid arguments '%s'" % args)

    acs = args_accumlator(acs_args, radix)
    acd = args_accumlator(acd_args, radix)

    if skip_args == "SKP":
        skip = 0b001
    elif skip_args == "SZC":
        skip = 0b010
    elif skip_args == "SNC":
        skip = 0b011
    elif skip_args == "SZR":
        skip = 0b100
    elif skip_args == "SNR":
        skip = 0b101
    elif skip_args == "SEZ":
        skip = 0b110
    elif skip_args == "SBN":
        skip = 0b111
    else:
        skip = 0b000

    return {
        "acs": acs["ac"],
        "acd": acd["ac"],
        "skip": skip,
    }

def args_device(args, radix):
    if args.endswith("."):
        args = args[:-1]
        radix = 10

    device = int(args, radix)
    if device < 0 or device > 63:
        raise ValueError("Invalid device value %02o" % device)

    return {
        "device": device,
    }

def args_accumlator_device(args, radix):
    ac_args, device_args = args.split(",")

    ac = args_accumlator(ac_args, radix)
    device = args_device(device_args, radix)

    return {
        "ac": ac["ac"],
        "device": device["device"],
    }

def args_acs_acd_trap(args, radix):
    acs_args, acd_args, trap_args = args.split(",")

    acs = args_accumlator(acs_args, radix)
    acd = args_accumlator(acd_args, radix)

    if trap_args.endswith("."):
        trap_args = trap_args[:-1]
        radix = 10
    trap = int(trap_args, radix)
    if trap < 0 or trap > 127:
        raise ValueError("Invalid trap value %d" % trap)

    return {
        "acs": acs["ac"],
        "acd": acd["ac"],
        "trap": trap,
    }

INSTRUCTION_MAP = {
    "LDA": (LDAInstruction, postfix_none, args_accumlator_displacement),
    "STA": (STAInstruction, postfix_none, args_accumlator_displacement),
    "ADD": (ADDInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "SUB": (SUBInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "NEG": (NEGInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "ADC": (ADCInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "MOV": (MOVInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "INC": (INCInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "COM": (COMInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "AND": (ANDInstruction, postfix_carry_shift_load, args_acs_acd_skip),
    "PSHA": (PSHAInstruction, postfix_none, args_accumlator),
    "POPA": (POPAInstruction, postfix_none, args_accumlator),
    "SAV": (SAVInstruction, postfix_none, args_none),
    "SAVE": (SAVInstruction, postfix_none, args_none),
    "MTSP": (MTSPInstruction, postfix_none, args_accumlator),
    "MTFP": (MTFPInstruction, postfix_none, args_accumlator),
    "MFSP": (MFSPInstruction, postfix_none, args_accumlator),
    "MFFP": (MFFPInstruction, postfix_none, args_accumlator),
    "JMP": (JMPInstruction, postfix_none, args_displacement),
    "JSR": (JSRInstruction, postfix_none, args_displacement),
    "ISZ": (ISZInstruction, postfix_none, args_displacement),
    "DSZ": (DSZInstruction, postfix_none, args_displacement),
    "RET": (RETInstruction, postfix_none, args_none),
    "TRAP": (TRAPInstruction, postfix_none, args_acs_acd_trap),
    "DIA": (DIAInstruction, postfix_device_control, args_accumlator_device),
    "DIB": (DIBInstruction, postfix_device_control, args_accumlator_device),
    "DIC": (DICInstruction, postfix_device_control, args_accumlator_device),
    "DOA": (DOAInstruction, postfix_device_control, args_accumlator_device),
    "DOB": (DOBInstruction, postfix_device_control, args_accumlator_device),
    "DOC": (DOCInstruction, postfix_device_control, args_accumlator_device),
    "SKP": (SKPInstruction, postfix_device_test, args_device),
    "NIO": (NIOInstruction, postfix_device_control, args_device),
}

def main():
    global labels
    global loc

    args = parse_args()
    loc = 0 if args.start == -1 else args.start

    macros = {"CPU": "63.", "TTI": "8.", "TTO": "9.", "RTC": "12."}
    labels = {}

    radix = args.radix

    data = {}

    with open(args.input_file, "r") as f:
        lines = f.readlines()

    number = 0
    for line in lines:
        try:
            number += 1
            # Remove comments
            if ";" in line:
                line = line.split(";")[0]

            # Remove leading and trailing whitespace
            line = line.strip()
            if not line:
                continue

            # Handle macros
            if "=" in line:
                name, value = line.split("=", 1)
                macros[name.strip()] = apply_macros(macros, value.strip())
                continue
            else:
                line = apply_macros(macros, line)

            # Handle .LOC directive
            if line.startswith(".LOC"):
                _, _loc = line.split()
                _loc = int(_loc, radix)
                if _loc < 0 or _loc > 0xFFFF:
                    print("Error: Invalid location %06o in file %s:%u" % (_loc, args.input_file, number))
                    exit(1)
                loc = _loc
                continue

            # Handle .RDX directive
            if line.startswith(".RDX"):
                _, _radix = line.split()
                _radix = int(_radix, 10)
                if _radix not in [2, 8, 10, 16]:
                    print("Error: Invalid radix %d in file %s:%u" % (_radix, args.input_file, number))
                    exit(1)
                radix = _radix
                continue

            # Check for overriding location
            if loc in data:
                print("Warning: Duplicate location %06o in file %s:%u" % (loc, args.input_file, number))

            # Handle label declaration
            if ":" in line:
                label, line = line.split(":", 1)
                label = label.strip()
                if label in labels and not labels[label].loc == Label.LOC_UNKNOWN:
                    print("Error: Label %s already defined at address %06o in file %s:%u" % (label, labels[label].loc, args.input_file, number))
                    exit(1)
                elif label in labels:
                    labels[label].loc = loc
                    for prev in labels[label].previous:
                        constructor, instruction_args = data[prev]
                        displacement = loc - prev
                        if displacement < -128 or displacement > 127:
                            print("Error: Unreachable label %s at location %06o to %06o in file %s:%u" % (label, loc, prev, args.input_file, number))
                            exit(1)
                        instruction_args["displacement"] = displacement
                        data[prev] = constructor(**instruction_args)
                else:
                    # New label
                    labels[label] = Label(label, loc)
                line = line.strip()

            # Skip lines with just label
            if not line:
                continue

            # Handle instructions
            if line[:4].upper() in INSTRUCTION_MAP:
                base = line[:4].upper()
                full, operands = line.split(None, 1)
                postfix = full[4:].upper()
            elif line[:3].upper() in INSTRUCTION_MAP:
                base = line[:3].upper()
                full, operands = line.split(None, 1)
                postfix = full[3:].upper()
            else:
                # Try to see if the line is data
                if line.endswith("."):
                    line = line[:-1]
                    _radix = 10
                else:
                    _radix = radix
                try:
                    data[loc] = RawData(int(line, _radix))
                    loc += 1
                except:
                    print("Error: Unknown instruction %s in file %s:%u" % (line, args.input_file, number))
                    exit(1)
                continue

            operands = operands.replace(" ", "")
            constructor, postfix_func, operand_func = INSTRUCTION_MAP[base]
            try:
                instruction_args = postfix_func(postfix)
                instruction_args.update(operand_func(operands, radix))
            except ValueError as e:
                print("Error: %s in file %s:%u" % (e, args.input_file, number))
                exit(1)

            if "displacement" in instruction_args and isinstance(instruction_args["displacement"], str):
                    displacement = instruction_args["displacement"]
                    if not displacement in labels:
                        labels[displacement] = Label(displacement, Label.LOC_UNKNOWN)
                    labels[displacement].previous.append(loc)
                    data[loc] = (constructor, instruction_args)
                    loc += 1
                    continue

            data[loc] = constructor(**instruction_args)
            loc += 1
        except Exception as e:
            print("Error: %s in file %s:%u" % (e, args.input_file, number))
            exit(1)

    # Check for any unresolved labels
    for label in labels:
        if labels[label].loc == Label.LOC_UNKNOWN:
            print("Error: Label %s used but not defined in file %s" % (label, args.input_file))
            exit(1)

    # Write the output file
    with open(args.output_file, "wb") as f:
        start = min(data.keys()) if args.start == -1 else args.start
        if min(data.keys()) < start:
            print("Warning: Start location %06o is less than the first instruction location %06o, these will be ignored" % (start, min(data.keys())))
        for loc in range(start, max(data.keys()) + 1):
            if loc in data:
                f.write(bytes(data[loc]))
            else:
                f.write(bytes(RawData(0)))

if __name__ == "__main__":
    main()
