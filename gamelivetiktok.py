import argparse
import asyncio
import random
import sys

W = 24
LANES = 3
TICK = 0.25

KEYS = {"left": -1, "right": 1, "a": -1, "d": 1}


class Game:
    def __init__(self):
        self.lane = 1
        self.score = 0
        self.over = False
        self.obstacles = []

    def step(self):
        if self.over:
            return
        if not self.obstacles or self.obstacles[-1]["x"] < W - 6:
            self.obstacles.append({"x": W - 1, "lane": random.randrange(LANES)})
        for o in self.obstacles:
            o["x"] -= 1
        hit = any(o["x"] == 2 and o["lane"] == self.lane for o in self.obstacles)
        self.obstacles = [o for o in self.obstacles if o["x"] > 0]
        if hit:
            self.over = True
            return
        self.score += 1

    def move(self, text):
        cmd = text.strip().lower().split()[0] if text.strip() else ""
        if cmd in KEYS:
            self.lane = max(0, min(LANES - 1, self.lane + KEYS[cmd]))
            return cmd
        return None

    def frame(self):
        rows = []
        for lane in range(LANES):
            cells = [" "] * W
            for o in self.obstacles:
                if o["lane"] == lane and 0 <= o["x"] < W:
                    cells[o["x"]] = "#"
            if lane == self.lane:
                cells[1] = "@"
            rows.append("|" + "".join(cells) + "|")
        status = f"score={self.score} lane={self.lane}"
        if self.over:
            status += "  GAME OVER - comment 'r' to restart"
        return "\n".join([status] + rows)


async def mock_comments(game, queue):
    sample = ["left", "right", "a", "d", "jump", "left", "right"]
    i = 0
    while True:
        await asyncio.sleep(0.7)
        cmd = sample[i % len(sample)]
        i += 1
        await queue.put((f"viewer{i}", cmd))
        if i % 5 == 0:
            await queue.put(("viewer", "r"))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", help="TikTok @username dang live (vd @isaackogz)")
    ap.add_argument("--mock", action="store_true", help="chay thu khong can live that")
    ap.add_argument("--seconds", type=float, default=0, help="tu dong dung sau N giay (de test)")
    args = ap.parse_args()
    if not args.user and not args.mock:
        ap.error("can --user hoac --mock")

    game = Game()
    queue = asyncio.Queue()
    deadline = asyncio.get_event_loop().time() + args.seconds if args.seconds else None

    if args.mock:
        asyncio.create_task(mock_comments(game, queue))
        print("[MODE] MOCK - comment gia. Nho: left/right/a/d, r=restart", flush=True)
    else:
        from TikTokLive import TikTokLiveClient
        from TikTokLive.events import CommentEvent, GiftEvent

        uid = args.user.lstrip("@")
        client = TikTokLiveClient(unique_id=uid)

        @client.on(CommentEvent)
        async def on_comment(event):
            if event.user is None:
                return
            await queue.put((event.user.nickname, event.comment))

        @client.on(GiftEvent)
        async def on_gift(event):
            if event.gift:
                await queue.put((event.user.nickname if event.user else "gift", "right"))

        asyncio.create_task(client.start())
        print(f"[MODE] LIVE @{uid}. Comment left/right/a/d dieu khien, r=restart", flush=True)

    while True:
        if deadline and asyncio.get_event_loop().time() >= deadline:
            print("[DONE] auto stop", flush=True)
            return
        while not queue.empty():
            who, text = await queue.get()
            cmd = text.strip().lower()
            if cmd == "r":
                game = Game()
                print(f"[RESTART] by {who}", flush=True)
            else:
                moved = game.move(text)
                if moved:
                    print(f"[MOVE] {who}: {moved}", flush=True)
        game.step()
        print("\033[H\033[J" + game.frame(), flush=True)
        await asyncio.sleep(TICK)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nstopped")
        sys.exit(0)
