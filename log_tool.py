#!/usr/bin/env python3
import argparse
import sys

VALID_LEVELS = {"INFO", "WARN", "ERROR"}


def parse_args():
    parser = argparse.ArgumentParser(description="Filter and summarize log files.")
    parser.add_argument('--level', help='Log level to filter (INFO, WARN, ERROR)',
                        type=str)
    parser.add_argument('--service', help='Service name to filter', type=str)
    parser.add_argument('--out', help='Output filename', type=str,
                        default='filtered_logs.txt')
    return parser.parse_args()


def normalize_level(level: str) -> str:
    return level.strip().upper()


def process_logs(level_filter, service_filter, output_file):
    valid_count = 0
    written_count = 0
    try:
        infile = open('logs.txt', 'r')
    except FileNotFoundError:
        print("Error: logs.txt not found", file=sys.stderr)
        sys.exit(1)

    with infile:
        lines = infile.readlines()

    out_lines = []
    for raw in lines:
        line = raw.rstrip('\n')
        parts = [p.strip() for p in line.split('|')]
        if len(parts) != 4:
            # invalid
            continue
        timestamp, level, service, message = parts
        lvl_upper = normalize_level(level)
        if lvl_upper not in VALID_LEVELS:
            continue
        valid_count += 1
        # apply filters
        if level_filter and lvl_upper != normalize_level(level_filter):
            continue
        if service_filter and service != service_filter:
            continue
        # format output line
        out_lines.append(f"{timestamp} | {lvl_upper} | {service} | {message}")
        written_count += 1

    # write output
    try:
        with open(output_file, 'w') as f:
            for l in out_lines:
                f.write(l + '\n')
    except Exception as e:
        print(f"Error writing to output file: {e}", file=sys.stderr)
        sys.exit(1)

    # summary
    print(f"Valid lines scanned: {valid_count}")
    print(f"Lines written: {written_count}")
    print(f"Output file: {output_file}")


if __name__ == '__main__':
    args = parse_args()
    level_arg = args.level
    service_arg = args.service
    out_arg = args.out
    process_logs(level_arg, service_arg, out_arg)
