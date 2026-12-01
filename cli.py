"""Project Euler command line: run solutions, compare snapshots and look after the repo.

python cli.py run 1 76                    # by problem ID
python cli.py run --range 1-100 --jobs 10 # inclusive range, 10 files in parallel
python cli.py snapshot --jobs 10          # everything, saved as private/snapshots/v<version>.csv
python cli.py diff 0.4.0 0.5.0            # compare two snapshots
python cli.py stats --unsolved            # solved counts, optionally with a list of problems
python cli.py lines                       # count code and test lines, and log the totals
python cli.py new 918 --range 920-925     # create solution files

`python cli.py <command> --help` shows each command's options.
"""

import argparse
import sys

from runner.__main__ import (
    add_diff_arguments,
    add_limit_arguments,
    add_selection_arguments,
    check_selection,
    run_diff,
    start,
)
from tools import lines, new, stats


def parse_range(text: str) -> list[int]:
    try:
        low, high = map(int, text.split('-'))
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected a range like 920-925, got {text!r}')
    return list(range(low, high + 1))


def build_parser() -> tuple[argparse.ArgumentParser, dict[str, argparse.ArgumentParser]]:
    # Returns the main parser and the parser of each command, which reports that command's errors
    parser = argparse.ArgumentParser(
        prog='python cli.py',
        description=__doc__,
        formatter_class=argparse.RawTextHelpFormatter,
    )
    commands = parser.add_subparsers(dest='command', required=True, metavar='command')

    # Run
    run = commands.add_parser('run', help='run solutions')
    add_selection_arguments(run)
    add_limit_arguments(run)
    run.add_argument(
        '--freeze',
        action='store_true',
        help='run from a copy, so edits made meanwhile are ignored',
    )

    # Snapshot
    snapshot = commands.add_parser('snapshot', help='run everything and save it as this version')
    add_limit_arguments(snapshot)
    snapshot.add_argument(
        '--force',
        action='store_true',
        help='overwrite an existing snapshot',
    )

    # Diff
    diff = commands.add_parser('diff', help='compare two snapshots')
    add_diff_arguments(diff)

    # Stats
    stats_cmd = commands.add_parser('stats', help='solved and attempted counts')
    which = stats_cmd.add_mutually_exclusive_group()
    for name in stats.LISTS:
        which.add_argument(
            f'--{name}',
            dest='list_name',
            action='store_const',
            const=name,
            help=f'also list the {name} problems',
        )

    # Log
    lines_cmd = commands.add_parser('lines', help='count code and test lines')
    lines_cmd.add_argument(
        '--no-log',
        action='store_true',
        help="don't append the totals to the log",
    )

    # Build new solution file
    new_cmd = commands.add_parser('new', help='create solution files')
    new_cmd.add_argument('ids', nargs='*', type=int, help='problem IDs')
    new_cmd.add_argument(
        '--range',
        type=parse_range,
        default=[],
        help='inclusive ID range, e.g. 920-925',
    )

    return parser, commands.choices


def main(argv: list[str] | None = None) -> int:
    parser, commands = build_parser()
    args = parser.parse_args(argv)
    match args.command:
        case 'run':
            check_selection(commands['run'], args)
            args.snapshot = args.force = False
            return start(args)
        case 'snapshot':
            args.ids, args.range, args.folder = [], None, None
            args.all = args.snapshot = args.freeze = True
            return start(args)
        case 'diff':
            return run_diff(args)
        case 'stats':
            return stats.main(args.list_name)
        case 'lines':
            return lines.main(log_path=None if args.no_log else lines.LINES_LOG)
        case 'new':
            numbers = sorted(set(args.ids) | set(args.range))
            if not numbers:
                commands['new'].error('give problem IDs or --range')
            return new.main(numbers)
    return 1


if __name__ == '__main__':
    sys.exit(main())
