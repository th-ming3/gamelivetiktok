# gamelivetiktok

Game chạy trong terminal, điều khiển bằng **comment TikTok Live**. Khán giả bình luận `left` / `right` / `a` / `d` để di chuyển nhân vật, `r` để chơi lại. Gift cũng điều khiển (`right`).

Không cần tài khoản TikTok, không cần API key, **miễn phí** (dùng thư viện `TikTokLive` + free tier signing của Euler Stream).

## Cài đặt

```bash
pip install TikTokLive
```

## Chạy thử không cần live

```bash
python gamelivetiktok.py --mock --seconds 10
```

## Nối vào livestream thật

```bash
python gamelivetiktok.py --user ten_nguoi_dung
```

Ví dụ streamer đang live `@isaackogz`:

```bash
python gamelivetiktok.py --user isaackogz
```

`--seconds N` tự dừng sau N giây (dùng để test). Nhấn `Ctrl+C` để thoát.

## Điều khiển

| Comment | Tác dụng |
| --- | --- |
| `left` / `a` | sang trái |
| `right` / `d` | sang phải |
| `r` | chơi lại |
| gift bất kỳ | sang phải |

## Cấu trúc

- `gamelivetiktok.py` — toàn bộ bot + game (asyncio: một task đọc comment, một vòng lặp game).

## Giấy phép

MIT. `TikTokLive` là dự án reverse-engineering không chính thức, không phải API chính thức của TikTok — TikTok có thể thay đổi giao thức bất cứ lúc nào.
