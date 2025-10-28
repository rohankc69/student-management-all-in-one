import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import AccuracyTest from './pages/AccuracyTest';
import Predictions from './pages/Predictions';
import APIIntegration from './pages/APIIntegration';
import AutomationDashboard from './pages/AutomationDashboard';
import SetupConfiguration from './pages/SetupConfiguration';
import UniversalServiceSetup from './pages/UniversalServiceSetup';
import HowToUse from './pages/HowToUse';
import TechnicalDocs from './pages/TechnicalDocs';
import EmailBroadcast from './pages/EmailBroadcast';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/accuracy-test" element={<AccuracyTest />} />
          <Route path="/predictions" element={<Predictions />} />
          <Route path="/api-integration" element={<APIIntegration />} />
          <Route path="/automation" element={<AutomationDashboard />} />
          <Route path="/automation/email-broadcast" element={<EmailBroadcast />} />
          <Route path="/setup" element={<SetupConfiguration />} />
          <Route path="/universal-services" element={<UniversalServiceSetup />} />
          <Route path="/how-to-use" element={<HowToUse />} />
          <Route path="/technical-docs" element={<TechnicalDocs />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
