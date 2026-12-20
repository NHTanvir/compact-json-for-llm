"""Token counts for three payload shapes, generated deterministically (shaped like a GitHub repo list, a weather sample and a nested config)."""

import random

from compact_json_for_llm import compare

rng = random.Random(7)
repos = [
    {
        "id": 1000 + i,
        "name": f"repo-{i}",
        "full_name": f"org/repo-{i}",
        "private": False,
        "stargazers_count": rng.randint(0, 5000),
        "language": rng.choice(["Python", "Go", "Rust", None]),
        "avatar_url": f"https://avatars.example/u/{i}?v=4",
        "description": rng.choice([None, "A small library for things"]),
    }
    for i in range(60)
]
weather = {
    "city": "Dhaka",
    "hourly": [
        {
            "t": f"2026-12-14T{h:02d}:00",
            "temp_c": round(18 + rng.random() * 8, 2),
            "humidity": rng.randint(40, 90),
            "wind_kph": round(rng.random() * 20, 1),
        }
        for h in range(24)
    ],
}
config = {
    "server": {"host": "0.0.0.0", "port": 8080, "tls": {"enabled": True, "cert": "/etc/ssl/cert.pem"}},
    "features": {"a": True, "b": False, "limits": {"rps": 50, "burst": 100}},
    "routes": [{"path": "/", "handler": "index"}, {"path": "/api", "handler": "api", "auth": True}],
}
for name, data in (("repo list", repos), ("weather", weather), ("nested config", config)):
    print(f"\n{name}")
    for fmt, tok, byt in compare(data):
        print(f"  {fmt:<14} {tok:>6} tokens {byt:>6} bytes")
