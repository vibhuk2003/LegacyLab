"""Reproducible local microbenchmark for the in-memory SQL action path."""
import argparse
import statistics
import time

from envs.legacy_data.env import LegacyLabEnvironment
from envs.legacy_data.models import LegacyAction


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=10000)
    args = parser.parse_args()
    env = LegacyLabEnvironment()
    action = LegacyAction(action_type="execute_sql", sql_query="SELECT COUNT(*) AS n FROM usr_accnts")
    samples = []
    try:
        for _ in range(args.iterations):
            started = time.perf_counter_ns()
            result = env.step(action)
            samples.append((time.perf_counter_ns() - started) / 1_000_000)
            if not result.success:
                raise RuntimeError(result.error_message)
        ordered = sorted(samples)
        p95 = ordered[min(len(ordered) - 1, int(len(ordered) * .95))]
        p99 = ordered[min(len(ordered) - 1, int(len(ordered) * .99))]
        print(f"iterations={len(samples)} throughput_rps={len(samples) / (sum(samples) / 1000):.1f} median_ms={statistics.median(samples):.4f} p95_ms={p95:.4f} p99_ms={p99:.4f}")
    finally:
        env.conn.close()


if __name__ == "__main__":
    main()
