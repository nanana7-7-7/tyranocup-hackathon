import DrawingCanvas from './components/DrawingCanvas';
import Gallary from './components/Gallary';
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

  if (path === "/gallary") {
    return <Gallary />;
  }

  return (
    <main>
      <h1>作品展示アプリ</h1>

      <a href="/draw">絵を描く</a>

      <br />

      <a href="/gallary">美術館に入る</a>
    </main>
  );
}

export default App;