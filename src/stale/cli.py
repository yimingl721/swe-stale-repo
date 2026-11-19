import argparse
import json
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(description="Controlled documentation intervention experiments")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("demo", help="Create a synthetic calibration fixture, not research data")
    p.add_argument("--output", required=True)
    p = sub.add_parser("candidates", help="Import selected SWE-bench Verified candidate records")
    p.add_argument("--ids", required=True)
    p.add_argument("--dataset-revision", required=True)
    p.add_argument("--records", help="Optional local JSONL snapshot instead of downloading")
    p.add_argument("--output", required=True)
    p = sub.add_parser("prepare-repos", help="Clone source mirrors outside agent workspaces")
    p.add_argument("--tasks", required=True)
    p = sub.add_parser("probe", help="Check served model and structured tool-call wiring")
    p.add_argument("--config", required=True)
    p = sub.add_parser("freeze", help="Run baseline/reference controls and freeze protocol")
    p.add_argument("--tasks", required=True)
    p.add_argument("--config", required=True)
    p.add_argument("--phase", choices=["calibration", "pilot", "main"], required=True)
    p.add_argument("--output", required=True)
    p = sub.add_parser("run", help="Collect missing scheduled attempts sequentially")
    p.add_argument("--lock", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--max-attempts", type=int)
    p = sub.add_parser("summarize", help="Generate descriptive tables and manual trace review sheet")
    p.add_argument("--runs", required=True)
    p.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            from .demo import make_demo
            result = make_demo(args.output)
        elif args.command == "candidates":
            from .data import candidates
            result = candidates(args.output, args.ids, args.dataset_revision, args.records)
        elif args.command == "prepare-repos":
            from .data import prepare_repos
            result = prepare_repos(args.tasks)
        elif args.command == "probe":
            from .protocol import probe, validate_config
            from .util import load
            config = load(args.config)
            validate_config(config)
            result = probe(config["model"])
        elif args.command == "freeze":
            from .protocol import freeze
            lock = freeze(args.tasks, args.config, args.output, args.phase)
            result = {"protocol_sha256": lock["protocol_sha256"], "attempts": len(lock["plan"])}
        elif args.command == "run":
            from .runner import collect
            if args.max_attempts is not None and args.max_attempts <= 0:
                raise ValueError("max-attempts must be positive")
            result = collect(args.lock, args.output, args.max_attempts)
        else:
            from .analysis import summarize
            result = summarize(args.runs, args.output)
        if result is not None:
            print(json.dumps(result, indent=2))
    except (ValueError, RuntimeError, OSError, KeyError) as exc:
        parser.exit(1, "error: %s\n" % exc)


if __name__ == "__main__":
    main()
