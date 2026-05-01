import argparse
from fetcher import fetch_quote, save_quote, list_quotes


def do_fetch(count):
    for _ in range(count):
        content, author = fetch_quote()
        save_quote(content, author)
        print(f'"{content}"')
        print(f"— {author}")
        print()


def do_list():
    quotes = list_quotes()
    if not quotes:
        print("尚無儲存的名言。")
        return
    for i, q in enumerate(quotes, 1):
        print(f"[{i}] {q['fetched_at']}")
        print(f'    "{q["content"]}"')
        print(f"    — {q['author']}")
        print()


def main():
    parser = argparse.ArgumentParser(description="隨機名言抓取工具")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--count", type=int, default=1, metavar="N", help="抓取 N 則名言（預設 1）")
    group.add_argument("--list", action="store_true", help="列出所有已儲存的名言")
    args = parser.parse_args()

    if args.list:
        do_list()
    else:
        do_fetch(args.count)


if __name__ == "__main__":
    main()
