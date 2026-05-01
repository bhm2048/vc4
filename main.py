from fetcher import fetch_quote, save_quote


def main():
    content, author = fetch_quote()
    save_quote(content, author)
    print(f"\"{content}\"")
    print(f"— {author}")


if __name__ == "__main__":
    main()
