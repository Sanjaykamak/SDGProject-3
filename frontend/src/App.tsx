import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import CropHealth from "./pages/CropHealth";
import DiseasePrediction from "./pages/DiseasePrediction";
import IrrigationAdvisor from "./pages/IrrigationAdvisor";
import YieldPrediction from "./pages/YieldPrediction";
import FarmMap from "./pages/FarmMap";
import Recommendations from "./pages/Recommendations";
import History from "./pages/History";
import DataPage from "./pages/DataPage";
import Alerts from "./pages/Alerts";
import About from "./pages/About";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/crop-health" element={<CropHealth />} />
          <Route path="/disease" element={<DiseasePrediction />} />
          <Route path="/irrigation" element={<IrrigationAdvisor />} />
          <Route path="/yield" element={<YieldPrediction />} />
          <Route path="/map" element={<FarmMap />} />
          <Route path="/recommendations" element={<Recommendations />} />
          <Route path="/history" element={<History />} />
          <Route path="/data" element={<DataPage />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/about" element={<About />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
