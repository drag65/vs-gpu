import { useState, useEffect } from 'react';
import { MainLayout } from './layouts/MainLayout';
import { Login } from './components/Login';
import { useStore } from './utils/store';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    // Expose test function
    if (import.meta.env.DEV) {
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        (window as any).testLoadDicom = (paths: string[]) => {
            const imageIds = paths.map((p: string) => `wadouri:${p}`);
            useStore.getState().setImageIds(imageIds);
            setIsLoggedIn(true);
        };
    }
  }, []);

  if (!isLoggedIn) {
    return <Login onLogin={() => setIsLoggedIn(true)} />;
  }

  return (
    <MainLayout />
  );
}

export default App;
