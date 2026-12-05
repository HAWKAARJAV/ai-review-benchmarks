"""Command line: python3 -m bench <command>. See BENCHMARK.md."""

import argparse
import json
import sys

from bench import collect, config, evidence, grading, prepare, report, review, score, verify_key
from bench.github import Runner
from bench.ledger import STATUSES, Ledger


def cmd_verify_key(args):
    result = verify_key.verify(config.load_key(), with_ci=not args.no_ci)
    path = verify_key.write(result)
    failed = [c for c in result["checks"] if not c["ok"]]
    print(f"{len(result['checks']) - len(failed)}/{len(result['checks'])} answer-key checks pass -> {path.relative_to(config.ROOT)}")
    for check in failed:
        print(f"FAIL {check['check']}: {check['detail']}")
    return 0 if not failed else 1


def provider_arg(value):
    if value not in config.load_providers():
        raise argparse.ArgumentTypeError(f"unknown provider {value!r}; add it to benchmark/providers.json")
    return value


def cmd_prepare_repo(args):
    prepare.prepare_repo(config.load_key(), args.provider, args.condition, args.owner, Runner(args.execute))
    if not args.execute:
        print("Dry run. Re-run with --execute to create the repository.")
    return 0


def cmd_open_prs(args):
    opened = prepare.open_prs(config.load_key(), args.provider, args.condition, args.owner,
                              Runner(args.execute), Ledger(config.LEDGER_PATH), args.repeat, args.retry)
    print(f"{len(opened)} PR(s) {'opened' if args.execute else 'planned (dry run)'}")
    return 0


def cmd_collect(args):
    collect.collect(Ledger(config.LEDGER_PATH), Runner(execute=True), args.provider, args.force)
    return 0


def cmd_mark(args):
    Ledger(config.LEDGER_PATH).record(args.attempt, status=args.status, note=args.note)
    return 0


def cmd_baseline(args):
    from bench import baseline_claude
    baseline_claude.run(config.load_key(), Ledger(config.LEDGER_PATH), args.condition,
                        args.cases.split(",") if args.cases else None, args.repeat)
    return 0


def all_claims():
    claims = {}
    for attempt, state in Ledger(config.LEDGER_PATH).attempts().items():
        if state.get("status") == "completed":
            claims[attempt] = review.load_claims(attempt)
    return claims


def cmd_claims(args):
    total = 0
    for attempt, state in sorted(Ledger(config.LEDGER_PATH).attempts().items()):
        raw = review.load_raw(attempt)
        if state.get("status") != "completed" or raw is None:
            continue
        found = review.extract_claims(attempt, raw)
        review.write_claims(attempt, found)
        total += len(found)
    print(f"{total} claim(s) extracted")
    return 0


def cmd_grade_sheet(args):
    claims = [c for rows in all_claims().values() for c in rows]
    rows = grading.grade_sheet(claims, config.load_key(), with_suggestions=args.with_suggestions)
    path = config.GRADING / "sheet.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    print(f"{len(rows)} claim(s) -> {path.relative_to(config.ROOT)}")
    return 0


def cmd_score(args):
    key, providers = config.load_key(), config.load_providers()
    ledger = Ledger(config.LEDGER_PATH)
    claims = all_claims()
    by_id = {c["claim_id"]: c for rows in claims.values() for c in rows}
    labels = grading.load_labels(config.LABELS_PATH)
    problems = grading.validate_labels(labels, by_id, key)
    if problems:
        print("Label problems:\n" + "\n".join(problems))
        return 1
    result = score.score(key, ledger.attempts(), claims, labels, providers)
    check_path = config.RESULTS / "answer_key_check.json"
    check = json.loads(check_path.read_text()) if check_path.exists() else None
    config.RESULTS.mkdir(exist_ok=True)
    (config.RESULTS / "scores.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    (config.RESULTS / "report.md").write_text(report.render(check, result, providers, ledger.attempts()))
    pages = evidence.write(ledger.attempts(), claims, labels, result["cells"])
    print(f"wrote results/scores.json, results/report.md and {pages} evidence page(s)")
    return 0


def cmd_all(args):
    for step in (cmd_verify_key, cmd_claims, cmd_score):
        code = step(args)
        if code:
            return code
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m bench")
    sub = parser.add_subparsers(required=True, dest="command")

    p = sub.add_parser("verify-key", help="prove every answer-key entry by running probes")
    p.add_argument("--no-ci", action="store_true", help="skip the starter CI smoke check per case")
    p.set_defaults(func=cmd_verify_key)

    for name, func, text in (("prepare-repo", cmd_prepare_repo, "create a private run repository"),
                             ("open-prs", cmd_open_prs, "open one PR per case in a run repository")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--provider", required=True, type=provider_arg)
        p.add_argument("--condition", required=True, choices=sorted(config.CONDITIONS))
        p.add_argument("--owner", required=True, help="GitHub user or org that owns the run repository")
        p.add_argument("--execute", action="store_true", help="run the commands instead of printing them")
        if name == "open-prs":
            p.add_argument("--repeat", type=int, default=1)
            p.add_argument("--retry", action="store_true",
                           help="close and reopen attempts recorded as error")
        p.set_defaults(func=func)

    p = sub.add_parser("collect", help="fetch first responses for requested attempts")
    p.add_argument("--provider", type=provider_arg)
    p.add_argument("--force", action="store_true", help="re-collect attempts already terminal")
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("mark", help="record a quota stop, error or other status by hand")
    p.add_argument("--attempt", required=True, help="condition/provider/case/rN")
    p.add_argument("--status", required=True, choices=sorted(STATUSES))
    p.add_argument("--note", required=True)
    p.set_defaults(func=cmd_mark)

    p = sub.add_parser("baseline", help="run the Claude fixed-prompt baseline")
    p.add_argument("--condition", required=True, choices=sorted(config.CONDITIONS))
    p.add_argument("--cases", help="comma-separated, default all cases of the condition")
    p.add_argument("--repeat", type=int, default=1)
    p.set_defaults(func=cmd_baseline)

    sub.add_parser("claims", help="split stored reviews into claims").set_defaults(func=cmd_claims)
    p = sub.add_parser("grade-sheet", help="write the blind grading sheet")
    p.add_argument("--with-suggestions", action="store_true")
    p.set_defaults(func=cmd_grade_sheet)
    sub.add_parser("score", help="validate labels and write results/report.md").set_defaults(func=cmd_score)
    p = sub.add_parser("all", help="verify-key, claims and score: rebuild every result from committed data")
    p.add_argument("--no-ci", action="store_true")
    p.set_defaults(func=cmd_all)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
