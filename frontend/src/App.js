import React from 'react';
import './App.css';
import SteganographyForm from './components/SteganographyForm';

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>🔐 Steganography Application</h1>
        <p>Hide and extract secret messages in images, audio, video, and text files</p>
      </header>
      <main className="App-main">
        <SteganographyForm />
      </main>
    </div>
  );
}

export default App;

