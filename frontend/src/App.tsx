import { Routes, Route } from "react-router-dom";
import OnboardingPage from "./pages/OnboardingPage";
import QuizPage from "./pages/QuizPage";
import ResultPage from "./pages/ResultPage";
import VerifyPage from "./pages/VerifyPage";

function App() {
  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-50 flex flex-col font-sans">
      <main className="flex-1 flex flex-col">
        <Routes>
          <Route path="/" element={<OnboardingPage />} />
          <Route path="/quiz/:imageId" element={<QuizPage />} />
          <Route path="/result/:imageId" element={<ResultPage />} />
          <Route path="/verify" element={<VerifyPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
