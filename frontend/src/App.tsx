import DrawingCanvas from './components/DrawingCanvas';
import Gallary from './components/Gallery';
import RoomsPage from './components/RoomsPage';
import './App.css';

function App() {
  const path = window.location.pathname;

  if (path === "/draw") {
    return (
      <main>
        <h1>お絵描き</h1>
        <DrawingCanvas />
      </main>
    );
  }

  if (path === "/gallary" || path === "/gallery") {
    return <Gallary />;
  }

  if (path === "/rooms") {
    return <RoomsPage />;
  }

  return (
    <main className="home">
      <div className="home-hero">
        <p className="home-kicker">AI MUSEUM</p>
        <h1 className="home-title">作品展示アプリ</h1>
        <p className="home-lead">
          絵を描くと、AIが「何の絵か」を判定して
          <br />
          ジャンルごとの部屋に飾ってくれる美術館です。
        </p>
      </div>

      <nav className="home-menu">
        <a className="home-card home-card-primary" href="/draw">
          <span className="home-card-icon">🎨</span>
          <span className="home-card-title">絵を描く</span>
          <span className="home-card-desc">
            キャンバスに描いて、AIに判定してもらおう
          </span>
        </a>

        <a className="home-card" href="/gallary">
          <span className="home-card-icon">🏛️</span>
          <span className="home-card-title">美術館に入る</span>
          <span className="home-card-desc">
            3Dの美術館を歩いて作品を見て回れる
          </span>
        </a>

        <a className="home-card" href="/rooms">
          <span className="home-card-icon">🖼️</span>
          <span className="home-card-title">部屋一覧を見る</span>
          <span className="home-card-desc">
            ラベルごとに分けられた作品を一覧で見る
          </span>
        </a>
      </nav>

      <ol className="home-steps">
        <li>
          <span className="home-step-num">1</span>
          絵を描く
        </li>
        <li>
          <span className="home-step-num">2</span>
          AIが判定する
        </li>
        <li>
          <span className="home-step-num">3</span>
          部屋に飾られる
        </li>
      </ol>
    </main>
  );
}

export default App;