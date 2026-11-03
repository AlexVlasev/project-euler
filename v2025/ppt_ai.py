import time
import argparse
from math import log

from helpers.pythagorean_triples import PPTIterator3, format_number, get_memory_usage


def main():
    parser = argparse.ArgumentParser(description='Generate Primitive Pythagorean Triples')
    parser.add_argument(
        'power',
        type=int,
        choices=range(13),
        help='Generate triples up to 10^power (max 12 for trillions)',
    )
    parser.add_argument(
        '--print', action='store_true', help='Print all triples (can be a lot for high powers)'
    )
    parser.add_argument(
        '--memory-track', action='store_true', help='Track memory usage during execution'
    )
    args = parser.parse_args()

    initial_memory = get_memory_usage()
    print(f"Initial memory usage: {initial_memory:.2f} MB")

    limit = 10**args.power
    minimum_depth = int(
        log(limit / 5, 3)
    )  # Minimum depth based on fastest-growing branch (pure additions)

    start_time = time.time()
    iterator = PPTIterator3(limit)

    # Process triples one by one without storing them all
    triple_count = 0
    peak_memory = initial_memory
    last_report_time = start_time

    for triple in iterator:
        triple_count += 1
        if args.print:
            print(triple)

        # Periodically track memory (every 5 seconds) if enabled
        if args.memory_track and time.time() - last_report_time > 5:
            current_memory = get_memory_usage()
            peak_memory = max(peak_memory, current_memory)
            print(
                f"Memory: {current_memory:7.2f} MB | Heap: {len(iterator.heap):,} | Triples: {triple_count:,}"
            )
            last_report_time = time.time()

    end_time = time.time()

    # Final memory measurement after processing
    final_memory = get_memory_usage()
    peak_memory = max(peak_memory, final_memory)

    execution_time = end_time - start_time

    print(f"\nLimit: 10^{args.power} = {format_number(limit)}")
    print(f"Found {triple_count:,} primitive Pythagorean triples with hypotenuse <= {limit:,}\n")
    print(f"Execution time: {execution_time:.3f} seconds")
    print(f"Initial memory usage: {initial_memory:.2f} MB")
    print(f"Final memory usage: {final_memory:.2f} MB")
    print(f"Peak memory usage (measured): {peak_memory:.2f} MB")
    print(f"Python memory delta: {final_memory - initial_memory:.2f} MB")
    print(f"Maximum heap size: {iterator.max_length:,}")
    print(f"Estimated minimum tree depth: {minimum_depth}")
    print(f"Maximum depth: {iterator.max_depth}")
    print(f"Minimum depth: {iterator.min_depth}")

    print(f"\nNote: Activity Monitor will show higher values due to Python interpreter")
    print(f"overhead and memory management which isn't reflected in these measurements.")


if __name__ == "__main__":
    main()
