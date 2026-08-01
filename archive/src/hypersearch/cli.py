"""CLI entry point for hypersearch vault management.

Usage:
    hypersearch vault add <title> --content <content> [--url <url>] [--source-type <type>] [--body-status <status>] [--force]
    hypersearch vault search <query> [--ranked] [--include-body] [-n <limit>]
    hypersearch vault list [-n <limit>]
    hypersearch vault show <id> [--body]
    hypersearch vault update <id> [--quality-score <float>] [--body-status <status>]
    hypersearch vault sync
    hypersearch vault graph hubs
    hypersearch vault backlinks <id>
    hypersearch run init <topic>
    hypersearch run status
    hypersearch run track [--phase <phase>] [--add-source <id> ...]
"""

import argparse
import json
import sys

from hypersearch.vault import VaultSearch, VaultStore
from hypersearch.vault.runs import PHASES, RunManager


def cmd_add(args: argparse.Namespace) -> None:
    content = args.content
    if content == "-":
        content = sys.stdin.read()

    store = VaultStore()
    try:
        note_id = store.add_note(
            title=args.title,
            content=content,
            url=getattr(args, 'url', None),
            source_type=getattr(args, 'source_type', 'web'),
            body_status=getattr(args, 'body_status', None),
            force=args.force,
        )
        store.close()
        print(json.dumps({"id": note_id, "status": "created"}))
    except ValueError as e:
        store.close()
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(2)


def cmd_search(args: argparse.Namespace) -> None:
    search = VaultSearch()
    results = search.search(
        args.query,
        include_body=args.include_body,
        limit=args.n,
        ranked=args.ranked,
    )
    search.close()
    print(json.dumps(results, indent=2, ensure_ascii=False))


def cmd_list(args: argparse.Namespace) -> None:
    store = VaultStore()
    notes = store.list_notes(limit=args.n)
    store.close()
    print(json.dumps(notes, indent=2, ensure_ascii=False))


def cmd_show(args: argparse.Namespace) -> None:
    store = VaultStore()
    note = store.get_note(args.id, include_body=args.body)
    store.close()
    if note:
        print(json.dumps(note, indent=2, ensure_ascii=False))
    else:
        print(f"Note not found: {args.id}", file=sys.stderr)
        sys.exit(1)


def cmd_update(args: argparse.Namespace) -> None:
    if args.quality_score is None and args.body_status is None:
        print(json.dumps({"error": "At least one of --quality-score or --body-status is required"}), file=sys.stderr)
        sys.exit(2)

    store = VaultStore()
    ok = store.update_note(
        args.id,
        quality_score=args.quality_score,
        body_status=args.body_status,
    )
    store.close()
    if not ok:
        print(f"Note not found: {args.id}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps({"id": args.id, "status": "updated"}))


def cmd_sync(_args: argparse.Namespace) -> None:
    store = VaultStore()
    stats = store.sync()
    store.close()
    print(json.dumps(stats))


def cmd_graph_hubs(args: argparse.Namespace) -> None:
    search = VaultSearch()
    hubs = search.graph_hubs(limit=args.n)
    search.close()
    print(json.dumps(hubs, indent=2, ensure_ascii=False))


def cmd_backlinks(args: argparse.Namespace) -> None:
    search = VaultSearch()
    links = search.backlinks(args.id)
    search.close()
    print(json.dumps(links, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser("hypersearch", description="Deep research vault CLI")
    sub = parser.add_subparsers(dest="command")

    # vault
    p_vault = sub.add_parser("vault", help="Vault management commands")
    vsub = p_vault.add_subparsers(dest="vault_command")

    # vault add
    p_add = vsub.add_parser("add", help="Add a note to the vault")
    p_add.add_argument("title")
    p_add.add_argument("--content", required=True, help="Note body (markdown); use - to read from stdin")
    p_add.add_argument("--url")
    p_add.add_argument("--source-type", default="web")
    p_add.add_argument(
        "--body-status",
        default=None,
        choices=["full", "partial", "empty", "paywall", "error"],
        help="Override computed body status",
    )
    p_add.add_argument("--force", action="store_true", help="Allow duplicate URLs")

    # vault search
    p_search = vsub.add_parser("search", help="Full-text search")
    p_search.add_argument("query")
    p_search.add_argument("--ranked", action="store_true")
    p_search.add_argument("--include-body", action="store_true")
    p_search.add_argument("-n", type=int, default=20)

    # vault list
    p_list = vsub.add_parser("list", help="List recent notes")
    p_list.add_argument("-n", type=int, default=50)

    # vault show
    p_show = vsub.add_parser("show", help="Show one note")
    p_show.add_argument("id")
    p_show.add_argument("--body", action="store_true", help="Include body text from markdown file")

    # vault update
    p_update = vsub.add_parser("update", help="Update note metadata")
    p_update.add_argument("id")
    p_update.add_argument("--quality-score", type=float)
    p_update.add_argument(
        "--body-status",
        choices=["full", "partial", "empty", "paywall", "error"],
    )

    # vault sync
    vsub.add_parser("sync", help="Rebuild SQLite index from markdown")

    # vault graph hubs
    p_hubs = vsub.add_parser("graph-hubs", help="Most-connected note clusters")
    p_hubs.add_argument("-n", type=int, default=20)

    # vault backlinks
    p_bl = vsub.add_parser("backlinks", help="Notes sharing domain with given note")
    p_bl.add_argument("id")

    # run
    p_run = sub.add_parser("run", help="Research run management")
    rsub = p_run.add_subparsers(dest="run_command")

    p_init = rsub.add_parser("init", help="Initialize a new research run")
    p_init.add_argument("topic", help="Topic slug or description")

    rsub.add_parser("status", help="Show current run status")

    p_track = rsub.add_parser("track", help="Update active run state (phase, source_ids)")
    p_track.add_argument("--phase", choices=PHASES, help="Advance to pipeline phase")
    p_track.add_argument(
        "--add-source",
        action="append",
        dest="add_sources",
        metavar="ID",
        help="Add a source id to the run manifest (repeatable, deduplicated)",
    )

    args = parser.parse_args()

    if args.command == "run":
        rman = RunManager()
        if args.run_command == "init":
            result = rman.init_run(args.topic)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            rman.close()
            if result.get("status") == "exists":
                # CLI contract: duplicate init with same slug is an error (T8).
                sys.exit(2)
        elif args.run_command == "status":
            result = rman.status()
            print(json.dumps(result, indent=2, ensure_ascii=False))
            rman.close()
        elif args.run_command == "track":
            try:
                result = rman.track(phase=args.phase, add_sources=args.add_sources)
            except ValueError as e:
                rman.close()
                print(json.dumps({"error": str(e)}), file=sys.stderr)
                sys.exit(2)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            rman.close()
        else:
            p_run.print_help()
            sys.exit(1)
        return

    if args.command != "vault":
        parser.print_help()
        sys.exit(1)

    commands = {
        "add": cmd_add,
        "search": cmd_search,
        "list": cmd_list,
        "show": cmd_show,
        "update": cmd_update,
        "sync": cmd_sync,
        "graph-hubs": cmd_graph_hubs,
        "backlinks": cmd_backlinks,
    }

    if args.vault_command in commands:
        commands[args.vault_command](args)
    else:
        p_vault.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
