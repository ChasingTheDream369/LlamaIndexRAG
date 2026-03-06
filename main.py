"""
main.py
Usage:
  python main.py ingest
  python main.py query "What does the revenue chart show?"
"""
import argparse

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest")
    pq = sub.add_parser("query")
    pq.add_argument("question")
    args = p.parse_args()

    if args.cmd == "ingest":
        from pipeline import ingest
        ingest()
        print("\nDone. Run: python main.py query \"your question\"")

    elif args.cmd == "query":
        from pipeline import query
        result = query(args.question)
        sep = "─" * 60
        print(f"\n{sep}\nQ: {args.question}\n{sep}\n")
        print(result["answer"])
        if result["sources"]:
            print(f"\nSources: {', '.join(result['sources'])}")
        if result["images"]:
            print("\nImages referenced:")
            for img in result["images"]:
                print(f"  {img}")
        print()


if __name__ == "__main__":
    main()
