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
    <main>
      <h1>作品展示アプリ</h1>

      <a href="/draw">絵を描く</a>

      <br />

      <a href="/gallary">美術館に入る</a>

      <br />

      <a href="/rooms">部屋一覧を見る</a>
    </main>
  );
}

export default App;


