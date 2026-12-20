import { useCallback, useEffect, useState } from "react";

type Drawing = {
  id: number;
  title: string;
  image_url: string;
  created_at: string;
};

type Room = {
  label: string | null;
  label_ja: string;
  drawings: Drawing[];
};

const roomKey = (room: Room) => room.label ?? "unknown";

export default function RoomsPage() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [openRooms, setOpenRooms] = useState<Set<string>>(new Set());

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch("/api/drawings/rooms");
      if (!response.ok) {
        throw new Error(`HTTP Error: ${response.status}`);
      }
      const data: Room[] = await response.json();
      setRooms(data);
      // 最初は一番作品の多い部屋だけ開いておく
      setOpenRooms(new Set(data.length > 0 ? [roomKey(data[0])] : []));
    } catch (e) {
      console.error(e);
      setError("作品の読み込みに失敗しました。");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const toggleRoom = (room: Room) => {
    setOpenRooms((prev) => {
      const next = new Set(prev);
      const key = roomKey(room);
      if (next.has(key)) {
        next.delete(key);
      } else {
        next.add(key);
      }
      return next;
    });
  };

  const openAll = () => setOpenRooms(new Set(rooms.map(roomKey)));
  const closeAll = () => setOpenRooms(new Set());

  const total = rooms.reduce((sum, room) => sum + room.drawings.length, 0);

  return (
    <main className="rooms-page">
      <header className="rooms-header">
        <h1>部屋一覧</h1>
        <p>これまでに描かれた作品を、AIが判定したラベルごとに展示しています。</p>
        <nav className="rooms-nav">
          <a href="/">トップへ</a>
          <a href="/draw">絵を描く</a>
          <a href="/gallary">美術館に入る</a>
          <button onClick={load} disabled={loading}>
            {loading ? "読み込み中…" : "再読み込み"}
          </button>
          <button onClick={openAll}>全部開く</button>
          <button onClick={closeAll}>全部閉じる</button>
        </nav>
        {!loading && !error && (
          <p className="rooms-total">
            全{total}作品・{rooms.length}部屋
          </p>
        )}
      </header>

      {loading && <p>読み込み中…</p>}
      {error && <p className="rooms-error">{error}</p>}
      {!loading && !error && rooms.length === 0 && (
        <p>まだ作品がありません。最初の1枚を描いてみよう。</p>
      )}

      {rooms.map((room) => {
        const open = openRooms.has(roomKey(room));
        return (
          <section key={roomKey(room)} className="room-section">
            <button
              className="room-toggle"
              onClick={() => toggleRoom(room)}
              aria-expanded={open}
            >
              <span className="room-toggle-title">
                {room.label ? `${room.label_ja}の部屋` : room.label_ja}
              </span>
              <span className="room-count">{room.drawings.length}作品</span>
              <span className={`room-chevron${open ? " open" : ""}`}>›</span>
            </button>

            {open && (
              <div className="room-grid">
                {room.drawings.map((drawing) => (
                  <figure key={drawing.id} className="room-work">
                    <img
                      src={drawing.image_url}
                      alt={drawing.title}
                      loading="lazy"
                    />
                    <figcaption>
                      <span className="room-work-title">{drawing.title}</span>
                      <span className="room-work-date">
                        {new Date(drawing.created_at).toLocaleString("ja-JP", {
                          month: "numeric",
                          day: "numeric",
                          hour: "2-digit",
                          minute: "2-digit",
                        })}
                      </span>
                    </figcaption>
                  </figure>
                ))}
              </div>
            )}
          </section>
        );
      })}
    </main>
  );
}
