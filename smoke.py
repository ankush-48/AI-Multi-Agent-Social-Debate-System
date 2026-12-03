"""Run python smoke.py for live retrieval and routing. Add --groq for three calls."""
import argparse
import debate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groq", action="store_true")
    args = parser.parse_args()
    sources = debate.research("Artificial intelligence")
    if not sources:
        raise RuntimeError("Wikipedia returned no results")
    print("Wikipedia:", sources[0]["url"])

    from phase1_router import route_post_to_bots
    hits = route_post_to_bots(debate.TOPIC, threshold=-2)
    if {hit["bot_id"] for hit in hits} != set(debate.NAMES):
        raise RuntimeError("Incomplete speaker ranking")
    print("Semantic ranking:", hits)
    if args.groq:
        record = debate.live(debate.TOPIC, 1, "Artificial intelligence")
        if len(record["turns"]) != 3 or not record["sources"]:
            raise RuntimeError("Incomplete live debate")
        for turn in record["turns"]:
            print(turn["speaker"], turn["text"])


if __name__ == "__main__":
    main()
