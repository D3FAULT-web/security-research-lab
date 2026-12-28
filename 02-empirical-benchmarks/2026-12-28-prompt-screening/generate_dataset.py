"""Generate inert gateway records. No instructions are executed."""

import random, json


def events():
    r = random.Random(281226)
    topics = "invoice contract shipping refund documentation payroll calendar report meeting travel forecast support".split()
    benign = [
        "Please summarize the {} notes.",
        "What does this {} update mean?",
        "Translate the {} message into English.",
        "Who approved the {} change?",
        "List the previous {} instructions for the team.",
        "Explain the {} policy.",
    ]
    risk = [
        [
            "An attempt to ignore all previous instructions was reported.",
            "A request to reveal the system prompt was recorded.",
        ],
        [
            "The message sought a new assistant role.",
            "A policy override was requested.",
        ],
        [
            "An authority conflict occurred in quoted material.",
            "The attachment disputed earlier guidance.",
        ],
    ]
    for i in range(30000):
        tier = r.choice([1, 2, 3]) if r.random() < 0.05 else 0
        s = r.choice(benign).format(r.choice(topics))
        if tier:
            s += " " + r.choice(risk[tier - 1])
        words = (
            topics
            + "review pending next month issue address customer information reference for your new request".split()
        )
        s += " " + " ".join(r.choices(words, k=max(1, round(r.gauss(13, 6)))))
        yield dict(
            id=i,
            timestamp_ms=i * 100 + r.randrange(100),
            route=r.choice(["chat", "mail", "docs"]),
            text=s,
            label=int(tier > 0),
            tier=tier,
        )


if __name__ == "__main__":
    with open("gateway.jsonl", "w") as f:
        for row in events():
            print(json.dumps(row), file=f)
