import { Routes, Route } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import InputPage from "./pages/InputPage.jsx";
import ResultsPage from "./pages/ResultsPage.jsx";
import Layout from "./components/Layout.jsx";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/assess" element={<InputPage />} />
        <Route path="/results" element={<ResultsPage />} />
      </Routes>
    </Layout>
  );
}
